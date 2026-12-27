"""Export captioned viewing copy and three local review clips sequentially."""

import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True)


def proofs(out):
    film = out / "film.mp4"
    for name in ("film.mp4", "subs.srt", "ambience.wav"):
        if not (out / name).is_file():
            raise FileNotFoundError(out / name)
    # Keep subtitle filenames literal within the filter, even if the parent path has spaces.
    param = "Fontname=DejaVu Sans,Fontsize=14,Bold=1,MarginV=28,Outline=1,Shadow=0"
    run(
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        film,
        "-map",
        "0:v",
        "-map",
        "0:a",
        "-vf",
        "subtitles=subs.srt:force_style='" + param + "'",
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-movflags",
        "+faststart",
        "Borrowed-Light.mp4",
        cwd=out,
    )
    for name, start in (("exchange", 0), ("leap", 9)):
        run(
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-ss",
            str(start),
            "-i",
            "Borrowed-Light.mp4",
            "-t",
            "11",
            "-vf",
            "scale=720:1280",
            "-preset",
            "veryfast",
            "-threads",
            "2",
            "-crf",
            "17",
            "-c:a",
            "aac",
            name + ".mp4",
            cwd=out,
        )
    run(
        sys.executable,
        ROOT / "render.py",
        "0",
        "240",
        "1280",
        "720",
        "fly-silent.mp4",
        "--fly",
        cwd=out,
    )
    run(
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        "fly-silent.mp4",
        "-i",
        "ambience.wav",
        "-t",
        "10",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-af",
        "afade=t=out:st=9:d=1",
        "city.mp4",
        cwd=out,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    proofs(parser.parse_args().out.resolve())
