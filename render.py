"""Borrowed Light. Render half-open frame intervals at 24 Hz."""

import json
import os
import subprocess
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from stage import Stage, unit
from stage import rotation as R

IDENTITY = np.eye(3)
ink = (0.055, 0.044, 0.11)
gold = (1.6, 0.78, 0.18)
teal = (0.08, 1.0, 0.95)
steel = (0.19, 0.25, 0.38)
skin = (0.96, 0.61, 0.38)
white = (0.96, 0.94, 0.83)
cues = json.loads(
    Path(
        os.environ.get("STUDIO_STORY", Path(__file__).with_name("story.json"))
    ).read_text()
)["cues"]


def ease(t, a, b):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def link(box, a, b, width, color):
    y = unit(b - a)
    x = unit(np.cross(y, [0, 0, 1] if abs(y[2]) < 0.98 else [1, 0, 0]))
    box(
        (a + b) / 2,
        (width, np.linalg.norm(b - a) + 0.04, width),
        color,
        np.array([x, y, np.cross(x, y)]).T,
    )


def pose(t):
    run = ease(t, 8.75, 9.35) * (1 - ease(t, 12.75, 13.1))
    leap = max(0, min(1, (t - 13) / 4))
    x = -1.22 + max(0, min(4, t - 9)) * 3 + 14 * leap + ease(t, 17, 17.6) * 0.55
    y = 16 * leap * (1 - leap)
    crouch = 0.23 * ease(t, 12.6, 12.96) * (1 - ease(t, 13, 13.3)) + 0.43 * ease(
        t, 16.85, 17.22
    ) * (1 - ease(t, 17.3, 19.8))
    return x, y, run, crouch


def actor(box, t, kid=False):
    x, y, run, bend = pose(t)
    jump = ease(t, 12.9, 13.65) * (1 - ease(t, 16.25, 17))
    if kid:
        x, y, run, bend, jump = 1.22, 0, 0, 0, 0
    # Keep the clear run lane on the near side of the roof.
    scale = 0.82 if kid else 1
    phase = 4 * pi * (t - 9)
    base = np.array([x, y, 0 if kid else 1.62 * ease(t, 7.9, 9.32)])
    yaw = (
        (-0.72 - 0.55 * ease(t, 9, 11) + 0.93 * ease(t, 17, 20))
        if kid
        else 0.72 + 0.85 * ease(t, 8, 9.5) - 1.98 * ease(t, 18, 21)
    )
    root = R(0, yaw)
    coat = (0.05, 0.64, 0.62) if kid else (0.96, 0.29, 0.065)
    accent = teal if kid else (ink if 13 <= t < 24.6 else gold)
    bob = 0.04 * abs(sin(phase)) * run + 0.018 * sin(4 * t)
    hip = np.array([0, 1.05 + bob - bend, 0])

    def put(p, s, c, r=IDENTITY):
        box(base + root @ p * scale, np.multiply(s, scale), c, root @ r)

    torso = R(0.3 * run + 0.48 * bend + 0.24 * jump, 0.09 * sin(phase) * run)

    def body(p, s, c, r=IDENTITY):
        put(hip + torso @ p, s, c, torso @ r)

    body([0, 0.48, 0], [1.02, 1, 0.67], coat)
    body([0, 0.12, 0], [1.05, 0.16, 0.7], ink)
    body([0, 0.5, 0.345], [0.07, 0.9, 0.03], white)
    body([0.27, 0.59, 0.35], [0.28, 0.21, 0.06], ink)
    body([0.27, 0.62, 0.39], [0.19, 0.05, 0.02], accent)
    body([0, 0.96, 0], [1.17, 0.24, 0.85], ink if kid else (0.77, 0.06, 0.085))
    for i in range(5):
        body(
            [-0.24, 0.92 - 0.08 * i, -0.43 - 0.245 * i],
            [0.32, 0.1, 0.36],
            coat if kid else (0.85, 0.06, 0.09),
            R(-0.27 + 0.24 * sin(t * 7 - i)),
        )
    nod = 0.15 * sin(3 * t) + 0.4 * bend - 0.13 * ease(t, 20, 22)
    head = torso @ R(
        nod, 0.24 * sin(t * 1.6) - 0.22 if not kid else 0.26, 0.09 * sin(t * 2)
    )

    def face(p, s, c, r=IDENTITY):
        put(hip + torso @ [0, 1.51, 0] + head @ p, s, c, head @ r)

    hair = (0.17, 0.09, 0.19) if kid else (0.105, 0.053, 0.075)
    face([0, 0, 0], [1.18, 1, 0.98], skin)
    face([0, 0.49, -0.07], [1.34, 0.37, 1.18], hair)
    face([0, 0.04, -0.45], [1.31, 1.05, 0.39], hair)
    if kid:
        face([0, 0.73, 0], [1.25, 0.33, 1.09], coat)
        face([0, 0.54, 0], [1.42, 0.21, 1.23], teal)
        face([0, 1, 0], [0.32, 0.29, 0.31], white, R(0, 0.2, 0.3))
    else:
        for i in range(-3, 4):
            face(
                [i * 0.176, 0.46 + 0.1 * sin(i * 2), 0.43],
                [0.28, 0.52 + 0.12 * cos(i), 0.32],
                hair,
                R(0.2, 0.05, -0.47),
            )
            face(
                [i * 0.19, 0.68, -0.11],
                [0.31, 0.35 + 0.23 * cos(i), 0.7],
                hair,
                R(-0.55, 0, -0.36),
            )
    blink = (t + (0.55 if kid else 1.1)) % 2.7 < 0.11 or 17.05 < t < 17.8
    smile = t > 26.6 or 7 < t < 8
    for d in [-1, 1]:
        face([0.61 * d, 0.11, 0], [0.15, 0.68, 0.74], hair)
        face([0.68 * d, -0.03, 0], [0.18, 0.44, 0.43], ink)
        face([0.78 * d, -0.03, 0], [0.03, 0.26, 0.25], accent)
        face([0.244 * d, -0.038, 0.505], [0.104, 0.028 if blink else 0.214, 0.04], ink)
        if not blink:
            face([0.244 * d - 0.02, 0.024, 0.53], [0.036, 0.044, 0.02], white)
        face(
            [0.25 * d, 0.128, 0.52],
            [0.22, 0.051, 0.035],
            hair,
            R(0, 0, d * (0.25 if run else -0.21)),
        )
        face([0.36 * d, -0.19, 0.498], [0.155, 0.041, 0.02], (0.91, 0.34, 0.25))
    talk = any(
        q["speaker"] == ("mint" if kid else "amber") and q["start"] <= t < q["end"]
        for q in cues
    )
    face([0, -0.264, 0.51], [0.19, 0.04 + talk * 0.088 * abs(sin(t * 16)), 0.03], ink)
    if smile:
        for d in [-1, 1]:
            face([0.12 * d, -0.24, 0.51], [0.095, 0.04, 0.03], ink, R(0, 0, d * 0.58))
    for d in [-1, 1]:
        cycle = ((t - 9) * 2 + (0.5 if d < 0 else 0)) % 1
        swing = max(0, 2 * cycle - 1)
        stride = (1 - 4 * cycle if cycle < 0.5 else -cos(pi * swing)) * run
        foot = np.array(
            [
                d * 0.265,
                0.14
                + 0.34 * sin(pi * swing) * run
                + jump * (0.31 + 0.2 * d * cos((t - 13) * 1.7)),
                0.375 * stride + 0.46 * d * jump * cos((t - 13) * 1.35),
            ]
        )
        thigh = hip + [d * 0.265, 0, 0]
        knee = (foot + thigh) / 2 + [
            0,
            0,
            0.05 + 0.39 * bend + 0.18 * jump + 0.4 * (foot[1] - 0.14),
        ]
        link(put, thigh, knee, 0.426, ink)
        link(put, knee, foot, 0.38, steel)
        put(foot + [0, 0, 0.061], [0.46, 0.25, 0.66], ink)
        put(foot + [0, -0.09, 0.06], [0.47, 0.09, 0.68], white)
        shoulder = hip + torso @ [0.65 * d, 0.79, 0]
        hand = shoulder + [
            0,
            -0.81 + 0.34 * abs(stride) + jump * (1.1 + 0.54 * d * cos((t - 13) * 1.2)),
            -0.61 * stride + 0.6 * jump * d * sin((t - 13) * 1.2),
        ]
        if d == (-1 if kid else 1):
            reach = ease(t, 4.7, 6) * (1 - ease(t, 7.15, 8.1))
            world = np.array([-d * 0.13, 1.54, 0.34])
            hand = hand * (1 - reach) + reach * (root.T @ (world - base) / scale)
            if kid:
                lift = ease(t, 19.75, 21.65)
                hand = hand * (1 - lift) + lift * np.array([-0.96, 2.83, 0.45])
            palm = base + root @ hand * scale
        elbow = (shoulder + hand) / 2 + [0.07 * d, -0.08, -0.104]
        link(put, shoulder, elbow, 0.358, coat)
        link(put, elbow, hand, 0.32, ink)
        put(hand, [0.32, 0.34, 0.34], skin)
    if y < 0.1:
        put([0, 0.008, 0], [1.29, 0.015, 0.85], (0.065, 0.06, 0.14))
    return palm


def city(box, t):
    rng = np.random.default_rng(27)
    for row in range(4):
        for i in range(-10, 17):
            x, z = i * 5 + rng.uniform(-1, 1), -9 - row * 10 - rng.uniform(0, 4)
            w = rng.uniform(2.2, 4.7)
            top = rng.uniform(-9, 3 + row * 3)
            box([x, top - 19, z], [w, 38, w], (-1, rng.uniform(0, 0.1), 0))
            box([x, top, z], [w + 0.2, 0.31, w + 0.2], steel)
            if i % 2:
                box([x, top + 0.88, z], [w * 0.66, 1.6, w * 0.63], ink)
                box([x, top + 2, z], [0.09, 2, 0.09], steel)
                box([x, top + 3, z], [0.14] * 3, gold)
    for start, end in [(-10, 11.45), (24, 42)]:
        mid = (start + end) / 2
        box([mid, -10, 0], [end - start, 19.7, 8], (-1, 0.05, 0))
        for x in np.arange(start, end, 1.5):
            for z in (-3, -1, 1, 3):
                box([x + 0.74, -0.12, z], [1.47, 0.24, 1.97], steel if z != 3 else ink)
            box([x + 0.74, -0.21, 4], [1.36, 0.074, 0.09], teal)
        for x in np.arange(start, end, 3):
            box([x, 0.63, -3.6], [0.14, 1.26, 0.14], ink)
            box([x, 1.31, -3.6], [0.19, 0.15, 0.19], gold)
        box([mid, 1, -3.6], [end - start, 0.09, 0.1], ink)
        box([mid, 0.54, -3.6], [end - start, 0.05, 0.05], steel)
    for i in range(130):
        box(
            [
                (i * 13.31 + t * 0.62) % 44 - 9,
                (i * 7.7 + t * 0.38) % 14 - 4,
                -(i * 0.79) % 10 - 10,
            ],
            [0.034] * 3,
            gold if i % 3 else teal,
        )


def scene(s, t, fly=False):
    box = s.box
    city(box, t)
    a = actor(box, t)
    b = actor(box, t, True)
    x, y, _, _ = pose(t)
    u = ease(t, 6, 6.7)
    light = a * (1 - u) + b * u + [0, 0.34, 0]
    dawn = ease(t, 22, 25)
    power = 0.42 + 0.21 * sin(t * 4) + 1.1 * ease(t, 20, 22)
    for i in range(2):
        box(light, [0.32] * 3, gold if i else white, R(t, i + t, t * 0.7))
    for i in range(22):
        j = t * 2 + i * 2.4
        r = 0.32 + (i % 5) * 0.059 + ease(t, 21.6, 25) * i
        box(light + [r * sin(j), 0.32 * cos(j * 4), r * cos(j)], [0.044] * 3, gold)
    if 9 < t < 17:
        for i in range(32):
            box(
                [x - i * 0.086, y + 1.9 + 0.36 * sin(i + t * 14), 1.19 + 0.32 * cos(i)],
                [0.31, 0.048, 0.055],
                gold,
            )
    portrait = s.aspect < 1
    if t < 3:
        eye = [2 - t * 0.62, 2 + t * 0.52, 6.9 - t * 0.37]
        aim = [0, 1.5, 0]
        lens = 66
    elif t < 6:
        eye = [-1.2 + t * 0.13, 2.35, 3.17]
        aim = [1.22, 2, 0]
        lens = 48
    elif t < 9:
        v = ease(t, 6.5, 8.9)
        eye = [0.24, 2.25, 2.6 + v * 4.1]
        aim = [-0.22 * v, 1.86, 0]
        lens = 54
    elif t < 13:
        v = t - 9
        eye = [x + 3.6 - v * 0.72, 1.18 + 0.33 * sin(v), 6.85]
        aim = [x + 0.13, 1.57, 1.1]
        lens = 52
    elif t < 17:
        v = (t - 13) / 4
        eye = [x + 3 - 6 * v, 2.8 + y * 0.72, 9 + 7 * sin(pi * v)]
        aim = [x, y + 1.33, 1]
        lens = 57
    elif t < 20:
        eye = [x - 3.4, 1.18 + (t - 17) * 0.45, 6.58]
        aim = [x, 1.44, 1]
        lens = 54
    elif t < 22:
        eye = [3.1, 1.29, 4.5 - t * 0.035]
        aim = [1, 2.04, 0]
        lens = 57
    elif t < 26:
        v = (t - 22) / 4
        eye = [2 + 9 * v, 2.4 + 11 * v, 5 + 22 * v]
        aim = [1 + 6 * v * v, 1 + 5 * v, -9 * v]
        lens = 62
    else:
        eye = [x - 2.6 + (t - 26) * 0.44, 2.35, 6.2 - 0.29 * (t - 26)]
        aim = [x, 2.4, 1.25]
        lens = 44
        light = np.array([x - 0.8, 2.6, 2.9])
        power = 0.21
    if fly:
        eye = [-6 + 3 * t, 4 + 2 * cos(t * 0.6), 6]
        aim = [3 + 2 * t, 1, -10]
        lens = 55
    return s.draw(
        eye, aim, lens if portrait else lens * 0.89, tuple(light), power, dawn
    )


if __name__ == "__main__":
    first, last, w, h = map(int, sys.argv[1:5])
    s = Stage(w, h)
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{w}x{h}",
            "-r",
            "24",
            "-i",
            "-",
            "-vf",
            "vflip",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            sys.argv[5],
        ],
        stdin=subprocess.PIPE,
    )
    for frame in range(first, last):
        proc.stdin.write(scene(s, frame / 24, "--fly" in sys.argv))
    proc.stdin.close()
    sys.exit(proc.wait())
