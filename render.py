"""Borrowed Light. Render half-open frame intervals at 24 Hz."""

import json
import os
import subprocess
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from acting import ease, hold, expression, knee_or_elbow, mouth, read_lips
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


lips = read_lips(os.environ.get("STUDIO_LIP"))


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


def lane_step(t, d, root, base):
    """Alternate planted world-space contacts during the turn into the run."""
    # Each target is the center of a stance. Transform it back into the turning rig.
    first = 7.9 if d < 0 else 8.185
    last = first + 0.285
    second = first + 0.57
    finish = second + 0.285

    def stance(z, angle):
        return np.array([-1.22, 0, z]) + R(0, angle) @ [0.265 * d, 0.14, 0]

    start = stance(0, 0.72)
    mid = stance(0.6 if d < 0 else 1.02, 1.13 if d < 0 else 1.36)
    end = stance(1.62, pi / 2)
    p = (
        start
        + (mid - start) * ease(t, first, last)
        + (end - mid) * ease(t, second, finish)
    )
    for moment in (first, second):
        if moment < t < moment + 0.285:
            p[1] += 0.214 * sin(pi * (t - moment) / 0.285)
    return root.T @ (p - base)


def actor(box, t, kid=False):
    x, y, run, bend = pose(t)
    jump = ease(t, 12.9, 13.65) * (1 - ease(t, 16.25, 17))
    if kid:
        x, y, run, bend, jump = 1.22, 0, 0, 0, 0
    # Keep the clear run lane on the near side of the roof.
    scale = 0.82 if kid else 1
    phase = 4 * pi * (t - 9)
    base = np.array([x, y, 0 if kid else 1.62 * ease(t, 7.9, 9.04)])
    yaw = (
        (-0.72 + 1.48 * ease(t, 9.12, 10.72) - 0.36 * ease(t, 19.4, 21.65))
        if kid
        else 0.72 + (pi / 2 - 0.72) * ease(t, 8, 9.04) - 2.10 * ease(t, 17.78, 19.89)
    )
    root = R(0, yaw)
    coat = (0.05, 0.64, 0.62) if kid else (0.96, 0.29, 0.065)
    accent = teal if kid else (ink if 13 <= t < 26.52 else gold)
    bob = 0.04 * abs(sin(phase)) * run + 0.018 * sin(4 * t)
    approach = hold(t, 4.54, 5.97, 7.13, 8.04)
    launch = hold(t, 12.42, 12.87, 12.97, 13.41) if not kid else 0
    landing = hold(t, 16.82, 17.21, 17.48, 18.54) if not kid else 0
    step = hold(t, 7.9, 8.53, 8.58, 9.32) if not kid else 0
    shift = 0.089 * sin(phase) * run + (0.07 if not kid else -0.07) * approach
    hip = np.array([shift, 1.05 + bob - bend - 0.063 * approach - 0.09 * step, 0])

    def put(p, s, c, r=IDENTITY):
        box(base + root @ p * scale, np.multiply(s, scale), c, root @ r)

    torso = R(
        0.29 * run
        + 0.48 * bend
        + 0.19 * jump
        + 0.29 * landing
        + 0.17 * launch
        + 0.08 * approach,
        -0.16 * cos(phase) * run + 0.17 * jump * sin(t * 1.56) - 0.14 * landing,
        -0.064 * run * sin(phase) - shift * 0.49 + 0.11 * step,
    )

    def body(p, s, c, r=IDENTITY):
        put(hip + torso @ p, s, c, torso @ r)

    body([0, 0.48, 0], [1.02, 1, 0.67], coat)
    body([0, 0.12, 0], [1.05, 0.16, 0.7], ink)
    body([0, 0.5, 0.345], [0.07, 0.9, 0.03], white)
    body([0.27, 0.59, 0.35], [0.28, 0.21, 0.06], ink)
    body([0.27, 0.62, 0.39], [0.19, 0.05, 0.02], accent)
    body([0, 0.935, 0], [1.14, 0.18, 0.78], ink if kid else (0.77, 0.06, 0.085))
    # The scarf is a connected ribbon. Its trailing edge responds later than the knot.
    end = np.array([-0.24, 0.94, -0.39])
    for i in range(7):
        pitch = (
            -0.9
            + 0.79 * max(run, jump)
            + 0.25 * sin(t * 5.1 - i * 0.64)
            + 0.58 * landing
        )
        rot = R(pitch, 0.22 * sin(i * 0.52 - 4 * t), 0)
        nxt = end + rot @ [0, 0, -0.206]
        body(
            (end + nxt) / 2,
            [0.29, 0.066, 0.247],
            white if i == 5 else coat if kid else (0.87, 0.07, 0.083),
            rot,
        )
        end = nxt
    tilt, turn, cant, gaze, up, worry, smile, closed = expression(t, kid)
    head = torso @ R(tilt, turn, cant)

    def face(p, s, c, r=IDENTITY):
        put(hip + torso @ [0, 1.579, 0] + head @ p, s, c, head @ r)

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
                [i * 0.176, 0.53 + 0.071 * sin(i * 2), 0.43],
                [0.28, 0.413 + 0.093 * cos(i), 0.32],
                hair,
                R(0.2, 0.05, -0.47),
            )
            face(
                [i * 0.19, 0.68, -0.11],
                [0.31, 0.35 + 0.23 * cos(i), 0.7],
                hair,
                R(-0.55, 0, -0.36),
            )
    openness = mouth(t, kid, cues, lips)
    iris = (0.04, 0.41, 0.47) if kid else (0.56, 0.226, 0.061)
    for d in [-1, 1]:
        face([0.61 * d, 0.11, 0], [0.15, 0.68, 0.74], hair)
        face([0.68 * d, -0.03, 0], [0.19, 0.49, 0.48], ink)
        face([0.785 * d, -0.03, 0], [0.036, 0.37, 0.36], accent)
        face([0.807 * d, -0.03, 0], [0.02, 0.254, 0.248], ink)
        face([0.821 * d, -0.03, 0], [0.016, 0.13, 0.14], accent)
        # Thin lids, irises and a fixed catchlight on the key side.
        h = (0.216 + 0.031 * worry - 0.035 * smile) * (1 - closed)
        ex = 0.238 * d
        ey = -0.046
        face([ex, ey + h * 0.46, 0.514], [0.237, 0.037, 0.03], hair, R(0, 0, d * 0.052))
        if h > 0.024:
            face([ex, ey, 0.50], [0.214, h, 0.019], white)
            ix = ex + gaze
            iy = ey + up * (1 - closed)
            face([ix, iy, 0.522], [0.138, h * 0.87, 0.017], ink)
            face([ix, iy - 0.011, 0.534], [0.12, 0.72 * h, 0.012], iris)
            face([ix, iy + 0.008, 0.546], [0.081, 0.59 * h, 0.014], ink)
            face(
                [ix - 0.026, iy + 0.038 * (1 - closed), 0.56],
                [0.042, min(0.04, h * 0.29), 0.016],
                (1.0, 0.98, 0.9),
            )
        brow = (
            0.134
            + 0.029 * worry
            + 0.046 * smile
            + 0.025 * d * hold(t, 3, 3.41, 4.3, 5.2)
        )
        face(
            [ex, brow, 0.527],
            [0.24, 0.043, 0.033],
            hair,
            R(0, 0, d * (-0.32 * worry - 0.12 * smile)),
        )
        face([0.353 * d, -0.192, 0.499], [0.144, 0.037, 0.017], (0.91, 0.33, 0.21))
        for i in range(2):
            face(
                [d * (0.338 + 0.058 * i), -0.186 + 0.014 * i, 0.514],
                [0.017, 0.018, 0.011],
                (0.54, 0.18, 0.11),
            )
    width = 0.119 + 0.088 * smile + 0.068 * openness
    low = -0.291 - 0.029 * openness
    face(
        [0, low, 0.513], [width, 0.032 + 0.114 * openness, 0.026], (0.18, 0.044, 0.087)
    )
    if openness > 0.29:
        face(
            [0, low - 0.035 * openness, 0.534],
            [width * 0.68, 0.038 * openness, 0.012],
            (0.94, 0.37, 0.34),
        )
    for d in [-1, 1]:
        slope = 0.69 * smile - 0.32 * worry
        face(
            [d * (width * 0.5 + 0.023), low + 0.037 * slope, 0.51],
            [0.081, 0.03, 0.03],
            (0.18, 0.044, 0.087),
            R(0, 0, d * slope),
        )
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
        if not kid:
            if 7.9 < t < 9.04:
                foot = lane_step(t, d, root, base)
                blend = ease(t, 8.9, 9.04)
                foot[2] += blend * 0.375 * stride
                foot[1] += blend * 0.34 * sin(pi * swing) * run

            foot[2] += 0.26 * d * landing + 0.28 * d * launch
            foot[0] += 0.14 * d * landing
        knee = knee_or_elbow(thigh, foot, np.array([0.07 * d, 0.0, 1.0]), 0.495)
        link(put, thigh, knee, 0.426, ink)
        link(put, knee, foot, 0.38, steel)
        put(foot + [0, 0, 0.061], [0.46, 0.25, 0.66], ink)
        put(foot + [0, -0.09, 0.06], [0.47, 0.09, 0.68], white)
        shoulder = hip + torso @ [0.65 * d, 0.79, 0]
        hand = shoulder + [d * 0.04, -0.86, 0.07]

        def to(point, weight):
            nonlocal hand
            hand = hand * (1 - weight) + np.array(point) * weight

        to(
            shoulder + [0.13 * d, -0.41 + 0.22 * max(0, -stride), 0.2 - 0.57 * stride],
            run,
        )
        to(shoulder + [0.18 * d, -0.36, -0.78], launch)
        arc = (t - 13) * pi / 4
        to(
            shoulder
            + [0.39 * d, 0.26 + 0.53 * d * cos(arc), 0.55 * d * sin(arc) + 0.19],
            jump,
        )
        to(shoulder + [0.2 * d, -0.71, 0.46 * d], landing)
        if kid and d == 1:
            to([0.34, 1.59, 0.68], hold(t, 2.61, 3.5, 4.65, 5.54))
            to([-0.06, 1.37, 0.81], hold(t, 7.24, 8.35, 19.97, 21.37))
        if not kid and d == -1:
            to([-0.51, 1.37, 0.71], hold(t, 5.17, 5.88, 6.81, 7.47))
            to([-0.15, 1.66, 0.63], hold(t, 25.66, 26.64, 28.43, 29.62))
        if d == (-1 if kid else 1):
            if not kid:
                to([0.53, 1.42, 0.8], 1 - ease(t, 4.69, 6.0))
            reach = ease(t, 4.7, 6) * (1 - ease(t, 7.15, 8.1))
            world = np.array([-d * 0.13, 1.54, 0.34])
            hand = hand * (1 - reach) + reach * (root.T @ (world - base) / scale)
            if kid:
                to([-0.32, 1.41, 0.76], hold(t, 7.15, 8.1, 19.67, 20.82))
                lift = ease(t, 19.75, 21.65)
                hand = hand * (1 - lift) + lift * np.array([-1.075, 2.81, 0.79])
            palm = base + root @ hand * scale
        elbow = knee_or_elbow(shoulder, hand, np.array([0.45 * d, -0.7, -1.0]), 0.464)
        link(put, shoulder, elbow, 0.358, coat)
        link(put, elbow, hand, 0.32, ink)
        put(hand, [0.32, 0.34, 0.34], skin)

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
            # Service decks, terraced rooflines and luminous corner ducts.
            if i % 3 == 0:
                for level in range(3):
                    span = w * (0.85 - 0.21 * level)
                    box(
                        [x, top + level * 1.18 + 0.62, z],
                        [span, 1.25, span],
                        (-1, 0.065, 0),
                    )
                    box(
                        [x, top + level * 1.18 + 1.26, z],
                        [span + 0.08, 0.074, span + 0.08],
                        gold if t > 21.9 + 0.069 * np.hypot(x - 1, z) else steel,
                    )
            if row < 2 and i % 3 == 1:
                for d in [-1, 1]:
                    box(
                        [x + w * 0.42 * d, top - 6, z + 0.51 * w],
                        [0.14, 11.4, 0.14],
                        steel,
                    )
                    box(
                        [x + w * 0.42 * d, top - 1.51, z + 0.54 * w],
                        [0.058, 2.47, 0.067],
                        teal,
                    )
    # Twin pylons support moving transit pods down in the chasm.
    for x in (13.55, 21.5):
        box([x, -9.4, -5], [0.46, 16, 0.52], ink)
        box([x, -1.32, -5], [0.29, 0.22, 0.37], teal)
    for h in (-3.1, -3.39):
        box([17, h, -5], [23, 0.15, 0.22], steel)
    for i in range(5):
        px = 10.8 + (t - 13) * 3 - i * 2.12
        box([px, -2.52, -5], [2, 0.94, 0.66], (0.69, 0.24, 0.12))
        box([px, -2.49, -4.65], [1.87, 0.45, 0.063], ink)
        for j in range(4):
            box([px - 0.68 + j * 0.46, -2.45, -4.6], [0.34, 0.29, 0.043], gold)
    # The relay crown gives the skyline a distinctive silhouette in the reveal.
    for d in (-1, 1):
        box([12 + 1.64 * d, 1, -19], [2.42, 25, 2.76], (-1, 0.07, 0))
        box([12 + 1.64 * d, 13.6, -19], [2.44, 0.2, 2.81], steel)
        box([12 + 1.65 * d, 12, -17.54], [0.11, 7, 0.09], gold if t > 23.3 else teal)
    for i in range(24):
        angle = 2 * pi * i / 24
        box(
            [12 + 2.2 * sin(angle), 15.3 + 2.2 * cos(angle), -19],
            [0.59, 0.184, 0.21],
            gold if t > 23.31 + i * 0.025 else steel,
            R(0, 0, -angle),
        )
    for start, end in [(-10, 11.45), (24, 42)]:
        mid = (start + end) / 2
        box([mid, -10, 0], [end - start, 19.7, 8], (-1, 0.05, 0))
        for x in np.arange(start, end, 1.5):
            for z in (-3, -1, 1, 3):
                box([x + 0.74, -0.12, z], [1.47, 0.24, 1.97], steel if z != 3 else ink)
            box([x + 0.74, -0.21, 4], [1.36, 0.074, 0.09], teal)
        # Paint, cable housings and gardens sit outside the running lane.
        for x in np.arange(start + 0.4, end, 0.75):
            box([x, 0.007, 2.86], [0.49, 0.009, 0.055], (0.84, 0.46, 0.092))
        for x in np.arange(start + 1, end, 5):
            box([x, 0.216, -2.91], [2.13, 0.43, 0.76], ink)
            box([x, 0.39, -2.5], [2.14, 0.072, 0.044], (0.59, 0.26, 0.098))
            for i in range(12):
                a = 0.19 * sin(2.1 * t + i)
                box(
                    [x - 0.95 + i * 0.17, 0.54 + 0.11 * cos(i), -2.92 + 0.18 * cos(i)],
                    [0.21, 0.55 + 0.22 * sin(i * 2.3), 0.19],
                    (0.052, 0.36 + 0.13 * cos(i), 0.26),
                    R(0.42 * cos(i), a, 0.64 * sin(i) + a),
                )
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
    dawn = ease(t, 23.5, 26.25)
    power = 0.48 + 0.14 * sin(t * 4) + 0.54 * ease(t, 20, 22)
    for i in range(2):
        box(light, [0.32] * 3, gold if i else white, R(t, i + t, t * 0.7))
    for i in range(22):
        j = t * 2 + i * 2.4
        r = 0.32 + (i % 5) * 0.059 + ease(t, 21.6, 25) * i
        box(light + [r * sin(j), 0.32 * cos(j * 4), r * cos(j)], [0.044] * 3, gold)
    # Spend the last sparks at takeoff. Fragments fall back on touchdown.
    if 9 < t < 13.63:
        for i in range(32):
            box(
                [x - i * 0.086, y + 1.9 + 0.36 * sin(i + t * 14), 1.19 + 0.32 * cos(i)],
                np.array([0.27, 0.044, 0.045]) * (1 - ease(t, 13, 13.65)),
                gold,
            )
    for stamp in (13, 17, 21.85):
        age = t - stamp
        if 0 <= age < 1.32:
            for i in range(48):
                angle = pi * i / 24
                if stamp == 21.85 and cos(angle) > 0.25:
                    continue
                r = (
                    (0.7 + age * (1.3 + (i % 5) * 0.34))
                    if stamp != 21.85
                    else 0.26 + age * 10
                )
                base = (
                    light
                    if stamp == 21.85
                    else np.array([10.8 if stamp == 13 else 25, 0.025, 1.62])
                )
                h = (
                    age * (1.75 + 0.32 * (i % 5) - 3.6 * age)
                    if stamp != 21.85
                    else 0.45 + 0.23 * sin(angle * 6) * age
                )
                if h >= 0 or stamp == 21.85:
                    box(
                        base + [r * sin(angle), h, r * cos(angle)],
                        np.array([0.06 + 0.11 * r, 0.05, 0.064])
                        * (1 - ease(age, 0.65, 1.32)),
                        steel if stamp == 17 else gold,
                        R(age * 2, -angle, 0),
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
        eye = [0.24, 2.25, 2.6 + v * 5.45 + 1.22 * ease(t, 7.88, 8.96)]
        aim = [-0.36 * v, 1.86, 0]
        lens = 54
    elif t < 13:
        v = t - 9
        eye = [x + 3.6 - v * 0.72, 1.18 + 0.33 * sin(v), 6.85]
        aim = [x + 0.34, 1.57, 1.1]
        lens = 55
    elif t < 17:
        v = (t - 13) / 4
        eye = [x + 3 - 6 * v, 2.8 + y * 0.72, 9 + 7 * sin(pi * v)]
        aim = [x, y + 1.33, 1]
        lens = 57
    elif t < 18.04:
        eye = [x - 3.4, 1.18 + (t - 17) * 0.45, 6.58]
        aim = [x + 0.67 * (1 - ease(t, 17.3, 18.85)), 1.44, 1]
        lens = 58
    elif t < 19.59:
        # Cut back to Mint on the call so the speaker is clear even without audio.
        eye = [3.61, 2.26, 2.52 - 0.22 * (t - 18)]
        aim = [1.22, 1.95, 0]
        lens = 43
    elif t < 22:
        eye = [3.1, 1.29, 4.5 - t * 0.035]
        aim = [0.95, 2.04, 0]
        lens = 57
    elif t < 26:
        v = (t - 22) / 4
        eye = [2 + 9 * v, 2.4 + 12 * v, 5 + 22 * v]
        aim = [1 + 6 * v * v, 1 + 6 * v, -9 * v]
        lens = 62
    else:
        eye = [x - 2.6 + (t - 26) * 0.26, 2.55, 6.3 - 0.23 * (t - 26)]
        aim = [x, 2.47, 1.51]
        lens = 44
        light = np.array([x - 0.8, 2.6, 2.9])
        power = (
            0.066 + 0.38 * hold(t, 26.24, 26.6, 26.68, 27.54) + 0.069 * ease(t, 26, 27)
        )
    if fly:
        eye = [-6 + 3 * t, 4 + 2 * cos(t * 0.6), 6]
        aim = [3 + 2 * t, 1, -10]
        lens = 55
    return s.draw(
        eye,
        aim,
        lens if portrait else lens * 0.89,
        tuple(light),
        power,
        dawn,
        t,
        (x, y, 1.62 * ease(t, 7.9, 9.04)),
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
