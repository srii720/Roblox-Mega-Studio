"""Offline reference intake, story treatments and 3D proof sheets."""

import argparse
import hashlib
import json
import sys
from math import cos, sin, pi
from pathlib import Path

import struct
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def intake(source, output):
    if source.stat().st_size > 25000000:
        raise ValueError("Reference exceeds 25 MB")
    data = source.read_bytes()
    if (
        not data.startswith(bytes.fromhex("89504e470d0a1a0a0000000d49484452"))
        or len(data) < 33
    ):
        raise ValueError("Expected PNG with IHDR")
    w, h = struct.unpack(">II", data[16:24])
    if not w or not h or max(w, h) > 16384 or w * h > 16000000:
        raise ValueError("Use a PNG up to 16 megapixels")
    key = hashlib.sha256(data).hexdigest()
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-y",
            "-f",
            "png_pipe",
            "-i",
            "pipe:0",
            "-frames:v",
            "1",
            "-vf",
            "scale=512:512:force_original_aspect_ratio=decrease",
            output / (key + ".png"),
        ],
        input=data,
        timeout=20,
        check=True,
    )
    return key


def treatment(premise, minutes):
    if not premise.strip() or len(premise) > 800 or not 1 <= minutes <= 60:
        raise ValueError("Give a short premise and 1–60 minutes")
    prompts = [
        "Show the rule and its immediate cost",
        "Introduce the siblings' incompatible goals",
        "Test a loophole and expose the danger",
        "Force a choice between safety and loyalty",
        "Make the cost visible",
        "Pay off the earlier choice and record the new rule",
    ]
    return dict(
        version=1,
        approval="draft",
        premise=premise,
        continuity={"before": [], "after": [], "rules": [], "cast": {}},
        sequences=[
            dict(
                start=i * minutes * 10,
                end=(i + 1) * minutes * 10,
                intent=prompt,
                beats=[
                    dict(
                        start=j,
                        end=min(j + 25, (i + 1) * minutes * 10),
                        action="",
                        dialogue="",
                        camera="",
                        sound="",
                    )
                    for j in range(i * minutes * 10, (i + 1) * minutes * 10, 25)
                ],
            )
            for i, prompt in enumerate(prompts)
        ],
    )


def sheet(output, cast):
    from render import Stage, actor, scene

    w, h = (300, 380) if cast else (270, 480)
    cols, rows = (4, 2) if cast else (3, 3)
    stage = Stage(w, h)
    canvas = np.empty((rows * (h + 30), cols * w, 3), dtype=np.uint8)
    canvas[:] = [16, 17, 32]
    labels = []
    times = [1, 4, 6.5, 11.2, 15, 17.3, 21.7, 25, 28]
    for i in range(cols * rows):
        if cast:
            kid = i >= 4
            a = (i % 4) * pi / 2 + (-0.72 if kid else 0.72)
            x = 1.22 if kid else -1.22
            actor(stage.box, 0.4, kid)
            raw = stage.draw(
                [x + 6 * sin(a), 1.7, 6 * cos(a)], [x, 1.6, 0], 39, [0, 0, 0], 0, 0
            )
            title = ("MINT" if kid else "AMBER") + f"   /   {90 * (i % 4)} deg"
        else:
            raw = scene(stage, times[i])
            title = f"SHOT  {i + 1:02}    /    {times[i]:05.2f} s"
        left, top = i % cols * w, i // cols * (h + 30)
        canvas[top : top + h, left : left + w] = np.frombuffer(raw, np.uint8).reshape(
            h, w, 3
        )[::-1]
        labels.append(
            f"drawtext=text='{title}':x={left + 10}:y={top + h + 7}:fontcolor=0xffcf72:fontsize=14"
        )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{cols * w}x{rows * (h + 30)}",
            "-i",
            "pipe:0",
            "-vf",
            ",".join(labels),
            "-frames:v",
            "1",
            output / ("cast.png" if cast else "boards.png"),
        ],
        input=canvas.tobytes(),
        check=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["reference", "outline", "build-assets", "boards"])
    p.add_argument("--png", type=Path)
    p.add_argument("--premise")
    p.add_argument("--minutes", type=int, default=9)
    p.add_argument("--out", type=Path, default=Path("build"))
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    if a.mode == "outline":
        if not a.premise:
            p.error("Supply --premise")
        with (a.out / "episode.json").open("x") as f:
            json.dump(treatment(a.premise, a.minutes), f, indent=2)
    elif a.mode == "reference":
        if not a.png:
            p.error("Supply --png")
        print(intake(a.png, a.out))
    else:
        sheet(a.out, a.mode == "build-assets")
