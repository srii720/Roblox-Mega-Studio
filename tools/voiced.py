"""Run the approved local speech environment, then the 3D environment, sequentially."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REVISION = "a71e4d38b236d968966a2002c4c895dbd12b1c3c"


def snapshot():
    home = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface"))
    hub = Path(os.environ.get("HF_HUB_CACHE", home / "hub"))
    return hub / "models--mlx-community--Kokoro-82M-bf16" / "snapshots" / REVISION


def produce(out, story, interpreter, model, size):
    # Do not resolve the virtualenv interpreter symlink. Its directory sets sys.prefix.
    out = out.resolve()
    story = story.resolve(strict=True)
    takes = out / "takes"
    production = out / "film"
    if not takes.exists():
        if not interpreter or not Path(interpreter).expanduser().is_file():
            raise ValueError("Supply --python with the isolated Kokoro interpreter")
        if not model.is_dir():
            raise ValueError("Supply --model with the local Kokoro-82M-bf16 snapshot")
        subprocess.run(
            [
                str(Path(interpreter).expanduser().absolute()),
                "-I",
                ROOT / "voice.py",
                model.resolve(),
                takes,
                "--story",
                story,
            ],
            check=True,
            env={**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"},
        )
    manifest = json.loads((takes / "takes.json").read_text(encoding="utf8"))
    cues = json.loads(story.read_text(encoding="utf8"))["cues"]
    if manifest != {
        q["id"]: {"text": q["text"], "speaker": q["speaker"]} for q in cues
    }:
        raise ValueError(
            "Existing takes belong to another script. Use a new output folder."
        )
    # The model has left memory before the GL process starts. The studio validates
    # and aligns every take before rendering the first shot.
    subprocess.run(
        [
            sys.executable,
            ROOT / "studio.py",
            "render",
            "--story",
            story,
            "--size",
            size,
            "--voices",
            takes,
            "--out",
            production,
        ],
        check=True,
    )
    return production / "film.mp4"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--python", default=os.environ.get("KOKORO_PYTHON"))
    p.add_argument("--model", type=Path, default=snapshot())
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--story", type=Path, default=ROOT / "story.json")
    p.add_argument("--size", default="1080x1920")
    args = p.parse_args()
    try:
        print(produce(args.out, args.story, args.python, args.model, args.size))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        p.exit(1, f"Voice production stopped. {exc}\n")
