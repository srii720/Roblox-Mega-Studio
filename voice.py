"""Generate local Kokoro takes or align prerecorded PCM takes to the edit."""

import argparse
import hashlib
import json
import os
import platform
import re
import wave
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

RATE = 48000
FPS = 24
CAST = {"narrator": "am_fenrir", "amber": "af_heart", "mint": "af_bella"}
# mlx-community/Kokoro-82M-bf16, a71e4d38b236d968966a2002c4c895dbd12b1c3c
FILES = {
    "config.json": "5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f",
    "kokoro-v1_0.safetensors": "4e9ecdf03b8b6cf906070390237feda473dc13327cb8d56a43deaa374c02acd8",
    "voices/af_bella.safetensors": "112d310468cbb3cf23404d3d0b50ad3adf017b87bf38bf9edd15f4ad572df6a3",
    "voices/af_heart.safetensors": "2c1c733b0e6576c810e268d3e440c21dea4e0f0131a3ba4cfc98d7fe6136d094",
    "voices/am_fenrir.safetensors": "9abed964b906c4cae6f404d9849e76260689aea862bc6ca85fc3f5207ba96538",
}


def takes(story):
    seen = set()
    previous = 0
    for cue in story["cues"]:
        name = cue["id"]
        if not re.fullmatch("[A-Za-z0-9_-]{1,64}", name) or name.lower() in seen:
            raise ValueError(f"Unsafe or duplicate cue id: {name}")
        if not previous <= cue["start"] < cue["end"] <= story["duration"]:
            raise ValueError(f"Overlapping or invalid cue: {name}")
        previous = cue["end"]
        seen.add(name.lower())
        yield cue, name + ".wav"


def read_take(path, limit):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 6000000:
        raise ValueError(f"Expected a regular WAV file up to 6 MB: {path}")
    with wave.open(str(path), "rb") as wav:
        n, hz, channels = wav.getnframes(), wav.getframerate(), wav.getnchannels()
        if wav.getsampwidth() != 2 or channels not in (1, 2) or not 8000 <= hz <= RATE:
            raise ValueError(f"Need PCM16 mono/stereo 8–48 kHz: {path}")
        size = round(n * RATE / hz)
        if not RATE // 20 <= size <= limit:
            raise ValueError(f"Take must last 50 ms to {limit / RATE:.3f}s: {path}")
        raw = np.frombuffer(wav.readframes(n), dtype="<i2")
    if raw.size != n * channels:
        raise ValueError(f"Truncated audio: {path}")
    mono = raw.reshape(n, channels).mean(axis=1) / 32768
    peak = np.max(np.abs(mono))
    if peak < 0.001 or peak >= 0.9999:
        raise ValueError(f"Silent or full-scale voice: {path}")
    samples = np.interp(np.arange(size) * hz / RATE, np.arange(n), mono)
    rms = np.sqrt(np.mean(samples**2))
    return samples * min(0.13 / rms, 0.68 / peak)


def manifest(story):
    return {
        q["id"]: {"text": q["text"], "speaker": q["speaker"]} for q in story["cues"]
    }


def align(story, voices):
    """Adjust subtitle spans in memory and return dry stems and speech envelopes."""
    metadata = voices / "takes.json"
    if metadata.is_symlink():
        raise ValueError("Expected a regular takes.json")
    if metadata.exists():
        if not metadata.is_file() or metadata.stat().st_size > 1000000:
            raise ValueError("Invalid takes.json")
        if json.loads(metadata.read_text(encoding="utf8")) != manifest(story):
            raise ValueError("Stale voice takes. Re-record changed text or speaker.")
    n = story["duration"] * RATE
    stems = {name: np.zeros((n, 2), np.float32) for name in ("dialogue", "narration")}
    frame = RATE // FPS
    mouths = {role: np.zeros(n // frame) for role in story["cast"]}
    for cue, filename in takes(story):
        role = cue["speaker"]
        first = round(cue["start"] * RATE)
        samples = read_take(voices / filename, round(cue["end"] * RATE) - first)
        last = first + len(samples)
        track = stems["narration" if role == "narrator" else "dialogue"]
        track[first:last] = samples[:, None]
        active = np.flatnonzero(np.abs(samples) >= 0.02 * np.max(np.abs(samples)))
        cue["start"] = (first + int(active[0])) / RATE
        cue["end"] = (first + int(active[-1]) + 1) / RATE
        block = np.pad(samples, (first % frame, -last % frame)).reshape(-1, frame)
        rms = np.sqrt(np.mean(block**2, axis=1))
        part = mouths[role][first // frame : first // frame + len(block)]
        part[:] = np.maximum(part, np.clip((rms - 0.005) / 0.16, 0, 1))
    lip = {"fps": FPS, "speakers": {k: v.round(4).tolist() for k, v in mouths.items()}}
    return stems, lip


def stage_model(source, target):
    for name, expected in FILES.items():
        path = source / name
        if not path.is_file() or path.stat().st_size > 330000000:
            raise ValueError(f"Missing or oversized local model file: {path}")
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        with path.open("rb") as src, dest.open("xb") as out:
            while chunk := src.read(1048576):
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest() != expected:
            raise ValueError(f"Wrong Kokoro snapshot or corrupt file: {path}")


def generate(story, source, out):
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise RuntimeError("Local synthesis requires native Apple Silicon macOS")
    for package, pin in {"mlx-audio": "0.6.13", "misaki": "0.9.4"}.items():
        if version(package) != pin:
            raise RuntimeError(f"Use the isolated environment with {package}=={pin}")
    version("en-core-web-sm")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    from mlx_audio.tts.utils import load

    if out.exists():
        raise FileExistsError(f"Choose a new takes directory: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / "Kokoro-82M-bf16"
        stage_model(source, root)
        model = load(root, model_type="kokoro")
        dest = Path(tmp) / "takes"
        dest.mkdir()
        for cue, filename in takes(story):
            text = " ".join(cue["text"].split())
            budget = round(cue["end"] * RATE) - round(cue["start"] * RATE)
            for speed in (1.0, 1.12, 1.25):
                parts = model.generate(
                    text, voice=CAST[cue["speaker"]], lang_code="a", speed=speed
                )
                samples = np.concatenate(
                    [np.asarray(x.audio, dtype=np.float32).ravel() for x in parts]
                )
                if not np.isfinite(samples).all() or not np.any(samples):
                    raise ValueError(f"Invalid generated take: {filename}")
                samples *= 0.85 / np.max(np.abs(samples))
                if len(samples) * RATE <= budget * model.sample_rate:
                    break
            else:
                raise ValueError(
                    f"Speech exceeds shot budget. Revise timing for {filename}"
                )
            with wave.open(str(dest / filename), "wb") as wav:
                wav.setparams((1, 2, model.sample_rate, 0, "NONE", ""))
                wav.writeframes(np.rint(samples * 32767).astype("<i2").tobytes())
            read_take(dest / filename, budget)
        (dest / "takes.json").write_text(
            json.dumps(manifest(story), indent=2), encoding="utf8"
        )
        dest.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--story", type=Path, default=Path(__file__).with_name("story.json")
    )
    args = parser.parse_args()
    generate(json.loads(args.story.read_text(encoding="utf8")), args.model, args.out)
