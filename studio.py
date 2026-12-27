"""Sequential shot production and media checks for the rooftop short."""

import argparse
import hashlib
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
FPS = 24
CUTS = [0, 3, 6, 9, 13, 17, 20, 22, 26, 30]
DEPS = ["moderngl", "glcontext", "numpy", "scipy"]


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def capture(*args):
    return subprocess.check_output(args)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, obj):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
    os.replace(f.name, path)


def versions(packages=DEPS):
    result = {}
    for dep in packages:
        try:
            result[dep] = metadata.version(dep)
        except metadata.PackageNotFoundError:
            result[dep] = "missing"
    return result


def doctor(voice_inputs=None):
    # Pre-recorded WAVs do not depend on an MLX installation. Report only
    # metadata from this interpreter, without importing models or networking.
    pins = {"mlx-audio": "0.6.13", "misaki": "0.9.4"}
    installed = versions(pins)
    report = dict(
        system=platform.platform(),
        python=sys.version,
        packages=versions(),
        optional_voice={
            "apple_silicon": platform.system() == "Darwin"
            and platform.machine() == "arm64",
            "installed": installed,
            "approved_versions": pins,
            "versions_match": installed == pins,
            "english_spacy_model": versions(["en-core-web-sm"])["en-core-web-sm"],
            "validated_wavs": sum(
                name.endswith(".wav") for name in (voice_inputs or {})
            ),
        },
        disk_free=shutil.disk_usage(ROOT).free,
        tools={
            k: shutil.which(k)
            for k in "ffmpeg ffprobe blender rojo luau codex claude agy".split()
        },
        agents=[
            k
            for k in ("CODEX_THREAD_ID", "CLAUDECODE", "ANTIGRAVITY_AGENT")
            if k in os.environ
        ],
    )
    report["physical_memory"] = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    limit = Path("/sys/fs/cgroup/memory.max")
    if limit.exists():
        report["cgroup_memory"] = limit.read_text().strip()
    try:
        import moderngl

        context = (
            moderngl.create_standalone_context(backend="egl")  # type: ignore[arg-type]  # ModernGL 5.13 stubs misdeclare each **setting as a dict.
            if sys.platform.startswith("linux")
            else moderngl.create_standalone_context()
        )
        with context as ctx:
            report["renderer"] = ctx.info["GL_RENDERER"]
    except Exception as exc:
        report["renderer_error"] = str(exc)
    print(json.dumps(report, indent=2))
    if (
        "renderer_error" in report
        or "missing" in report["packages"].values()
        or not all(report["tools"][key] for key in ("ffmpeg", "ffprobe"))
    ):
        raise ValueError("Check installed wheels, FFmpeg and OpenGL context above")


def probe(path, frames, size=None, audio=False):
    info = json.loads(
        capture("ffprobe", "-v", "error", "-show_streams", "-of", "json", path)
    )
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if (
        not video
        or int(video["nb_frames"]) != frames
        or video["avg_frame_rate"] != "24/1"
        or abs(float(video["duration"]) - frames / FPS) > 0.001
    ):
        raise ValueError(f"{path}: expected {frames} frames at 24 fps")
    if size and [video["width"], video["height"]] != size:
        raise ValueError(f"{path}: unexpected dimensions")
    if audio:
        streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
        if (
            len(streams) != 1
            or abs(float(streams[0]["duration"]) - frames / FPS) > 0.06
        ):
            raise ValueError(f"{path}: missing audio or track drift")


def qa(path, frames=720):
    import numpy as np

    probe(path, frames, audio=True)
    ff = ["ffmpeg", "-v", "error", "-xerror", "-i", path]
    raw = capture(*ff, "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-")
    gray = np.frombuffer(raw, np.uint8).reshape(frames, -1)
    black = np.where(gray.max(axis=1) < 8)[0]
    if len(black):
        raise ValueError(f"Black at frame {black[0]}")
    change = np.mean(np.abs(np.diff(gray.astype("int16"), axis=0)), axis=1)
    boundaries = np.r_[0, np.flatnonzero(change > 0.1) + 1, frames]
    frozen = np.where(np.diff(boundaries) > FPS * 1.5)[0]
    if len(frozen):
        raise ValueError(f"Possible freeze from frame {boundaries[frozen[0]]}")
    samples = np.frombuffer(capture(*ff, "-vn", "-f", "f32le", "-"), "<f4")
    peak = float(np.abs(samples).max())
    if not 0.001 < peak < 1:
        raise ValueError(f"Silent or clipped audio: peak {peak}")
    return {"frames": frames, "audio_peak": peak, "sha256": digest(path)}


def dimensions(spec):
    if not re.fullmatch(r"[0-9]{2,4}x[0-9]{2,4}", spec):
        raise ValueError("Use WIDTHxHEIGHT")
    w, h = map(int, spec.split("x"))
    if min(w, h) < 64 or max(w, h) > 3840 or w % 2 or h % 2 or w * h > 8294400:
        raise ValueError("Use even dimensions from 64px up to UHD")
    return [w, h]


def cache_valid(path, record, key):
    return (
        record.get("key") == key
        and path.is_file()
        and record.get("sha256") == digest(path)
    )


def prepare_voices(work, source, story, voices):
    """Validate, mix and derive alignment from the same takes used for video."""
    from voice import takes as cue_files

    voices = voices.resolve()
    takes = {}
    names = [filename for _, filename in cue_files(story)]
    manifest = voices / "takes.json"
    if manifest.exists() or manifest.is_symlink():
        names.append(manifest.name)
    for name in names:
        take = voices / name
        if take.is_symlink() or not take.is_file() or take.stat().st_size > 6_000_000:
            raise ValueError(
                f"Expected a regular local voice file up to 6 MB at {take}"
            )
        takes[take.name] = digest(take)
    run(sys.executable, ROOT / "audio.py", work, "--story", source, "--voices", voices)
    if any(digest(voices / name) != sha for name, sha in takes.items()):
        raise ValueError(
            "Voice inputs changed during alignment. Retry with stable files."
        )
    return takes


def check_reused_takes(prior, state):
    """Detect unchanged manual WAVs reused after a line or speaker edit."""
    old = {cue["id"]: cue for cue in prior.get("cues", [])}
    for cue in state.get("cues", []):
        filename = cue["id"] + ".wav"
        previous = old.get(cue["id"])
        if (
            not previous
            or prior.get("voice_inputs", {}).get(filename)
            != state["voice_inputs"][filename]
        ):
            continue
        if (
            previous["speaker"] != cue["speaker"]
            or previous["text"].split() != cue["text"].split()
        ):
            raise ValueError(
                f"Stale voice after script edit. Replace {filename} for this version."
            )


def render_shots(out, size, shots, force, state, story, lip=None):
    deps = versions()
    inputs = {p.name: digest(p) for p in sorted(ROOT.glob("*.py"))}
    inputs["story.json"] = state["screenplay_sha256"]
    inputs["ffmpeg"] = capture("ffmpeg", "-version").decode().splitlines()[0]
    previous = out / "handoff.json"
    prior = json.loads(previous.read_text()) if previous.exists() else {}
    past = prior.get("shots", {})
    env = {**os.environ, "STUDIO_STORY": str(story.resolve())}
    env.pop("STUDIO_LIP", None)
    if lip is not None:
        check_reused_takes(prior, state)
        env["STUDIO_LIP"] = str(lip.resolve())
        inputs["lip.json"] = digest(lip)
        inputs.update(
            {f"voices/{name}": sha for name, sha in state["voice_inputs"].items()}
        )
    elif prior.get("voice_inputs"):
        raise ValueError(
            "This build uses --voices. Supply the takes or use a fresh --out directory."
        )
    state.update(inputs=inputs, dependencies=deps, size=size, shots={})
    for index, (start, end) in enumerate(zip(CUTS, CUTS[1:]), 1):
        name = f"s{index:02}"
        path = out / (name + ".mp4")
        bounds = [start * FPS, end * FPS]
        key = hashlib.sha256(
            json.dumps([inputs, deps, size, bounds, FPS], sort_keys=True).encode()
        ).hexdigest()
        if index != force and cache_valid(path, past.get(name, {}), key):
            state["shots"][name] = dict(
                key=key,
                frames=bounds,
                status="ready",
                file=path.name,
                sha256=past[name]["sha256"],
            )
        else:
            state["shots"][name] = dict(key=key, status="pending", frames=bounds)
    save(previous, state)
    for index, (name, item) in enumerate(state["shots"].items(), 1):
        if item["status"] == "ready" or (shots and index not in shots):
            continue
        path = out / (name + ".mp4")
        start, end = item["frames"]
        print(f"Rendering {name} [{start}, {end})", flush=True)
        with tempfile.TemporaryDirectory(dir=out) as folder:
            tmp = Path(folder) / path.name
            run(
                sys.executable,
                ROOT / "render.py",
                *map(str, [start, end, *size]),
                tmp,
                env=env,
            )
            probe(tmp, end - start, size)
            os.replace(tmp, path)
        item.update(status="ready", file=path.name, sha256=digest(path))
        save(previous, state)


def validate(story):
    if story["version"] != 1 or story["duration"] != CUTS[-1]:
        raise ValueError("Expected version 1 and a 30-second timeline")
    if not story["title"].strip() or not story["rule"].strip():
        raise ValueError("Missing title or world rule")
    if set(story["cast"]) != {"amber", "mint", "narrator"}:
        raise ValueError("The rooftop scene requires Amber, Mint and narrator")
    if [x for x, action in story["beats"] if action.strip()] != CUTS[:-1] or len(
        story["beats"]
    ) != 9:
        raise ValueError("Shot timings differ from the animated scene")
    if not story["cues"]:
        raise ValueError("At least one cue is required")
    ids = set()
    end = 0
    for cue in story["cues"]:
        if (
            not isinstance(cue["id"], str)
            or not cue["id"]
            or cue["id"] in ids
            or cue["speaker"] not in story["cast"]
            or not cue["text"].strip()
            or not end <= cue["start"] < cue["end"] <= 30
        ):
            raise ValueError(f"Invalid cue {cue}")
        ids.add(cue["id"])
        end = cue["end"]


def verify_captions(encoded, expected):
    def stamps(lines):
        return [line.strip() for line in lines.splitlines() if " --> " in line]

    if not stamps(expected) or stamps(encoded) != stamps(expected):
        raise ValueError("Caption track missing or shifted")


def export(out, state, work):
    if any(x["status"] != "ready" for x in state["shots"].values()):
        raise ValueError("Missing or stale shots. Run resume at the same size first.")
    playlist = work / "shots.txt"
    playlist.write_text(
        "".join(f"file '../{item['file']}'\n" for item in state["shots"].values())
    )
    target = work / "film.mp4"
    run(
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        playlist,
        "-i",
        work / "mix.wav",
        "-i",
        work / "subs.srt",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-map",
        "2:s",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-c:s",
        "mov_text",
        "-disposition:s:0",
        "default",
        "-movflags",
        "+faststart",
        target,
    )
    state["qa"] = qa(target)
    # Check the encoded track itself, including mux-time timing changes.
    encoded = capture(
        "ffmpeg", "-v", "error", "-i", target, "-map", "0:s:0", "-f", "srt", "-"
    ).decode()
    verify_captions(encoded, (work / "subs.srt").read_text())
    state["outputs"] = {}
    for file in sorted(work.iterdir()):
        if file.name == "lip.json" or file.suffix in (".wav", ".vtt", ".srt", ".mp4"):
            state["outputs"][file.name] = digest(file)
            os.replace(file, out / file.name)
    save(out / "handoff.json", state)
    print(out / "film.mp4", state["qa"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices="doctor init validate storyboard preview render resume repair qa export".split(),
    )
    parser.add_argument("--out", type=Path, default=Path("build"))
    parser.add_argument("--story", type=Path, default=ROOT / "story.json")
    parser.add_argument("--size", help="WIDTHxHEIGHT, even dimensions")
    parser.add_argument("--shot", type=int, choices=range(1, 10))
    parser.add_argument("--media", type=Path)
    parser.add_argument(
        "--voices",
        type=Path,
        help="Directory of approved local PCM16 WAVs named <cue-id>.wav. Repeat on resume.",
    )
    args = parser.parse_args()
    cmd = args.command
    if args.voices is not None and cmd in ("init", "storyboard", "qa"):
        parser.error(f"--voices does not apply to {cmd}")
    if cmd == "doctor" and args.voices is None:
        return doctor()
    out = args.out.resolve()
    if cmd == "qa":
        print(qa(args.media.resolve() if args.media else out / "film.mp4"))
        return
    if out == ROOT or ROOT.is_relative_to(out):
        raise ValueError("Use a separate build directory")
    story = json.loads(args.story.read_text())
    validate(story)
    if cmd in ("validate", "doctor"):
        if args.voices is not None:
            with tempfile.TemporaryDirectory() as folder:
                takes = prepare_voices(Path(folder), args.story, story, args.voices)
            if cmd == "doctor":
                return doctor(takes)
            print(f"Validated {len(story['cues'])} recorded cues")
        print("Valid rooftop continuity, timing and speakers")
        return
    out.mkdir(parents=True, exist_ok=True)
    if cmd == "init":
        with (out / "story.json").open("x") as f:
            json.dump(story, f, indent=2)
        return
    if cmd == "storyboard":
        lines = [f"# {story['title']}", story["rule"]]
        for (start, action), end in zip(story["beats"], CUTS[1:]):
            lines.append(f"## {start}–{end}s · {action}")
            lines.extend(
                f"{c['speaker']} ({c['start']}s) — {c['text']}"
                for c in story["cues"]
                if start <= c["start"] < end
            )
        (out / "storyboard.md").write_text("\n\n".join(lines) + "\n")
        return
    if cmd == "repair" and not args.shot:
        parser.error("repair requires --shot")
    if cmd == "export" and args.shot:
        parser.error("export needs all shots")
    spec = args.size
    if (
        not spec
        and cmd in ("repair", "resume", "export")
        and (out / "handoff.json").exists()
    ):
        spec = "x".join(
            map(str, json.loads((out / "handoff.json").read_text())["size"])
        )
    size = dimensions(spec or ("1280x720" if cmd == "preview" else "1920x1080"))
    state = dict(
        version=1,
        fps=FPS,
        screenplay_version=story["version"],
        screenplay_sha256=digest(args.story),
        characters=list(story["cast"]),
        assets=["rooftop", "light"],
        cues=story["cues"],
    )
    shots = [args.shot] if args.shot else []
    with tempfile.TemporaryDirectory(dir=out) as folder:
        work = Path(folder)
        lip = None
        if args.voices is not None:
            if args.voices.resolve() == out:
                raise ValueError("Keep the --voices directory separate from --out")
            state["voice_inputs"] = prepare_voices(work, args.story, story, args.voices)
            lip = work / "lip.json"
        render_shots(
            out,
            size,
            [-1] if cmd == "export" else shots,
            args.shot if cmd == "repair" else None,
            state,
            args.story,
            lip,
        )
        if not shots:
            if lip is None:
                run(sys.executable, ROOT / "audio.py", work, "--story", args.story)
            export(out, state, work)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        OSError,
        subprocess.CalledProcessError,
        TypeError,
        KeyError,
        AttributeError,
    ) as exc:
        sys.exit(f"Studio: {exc}")
