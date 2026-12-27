"""Performance beats for the rooftop siblings. Angles in radians, time in seconds."""

import json
from pathlib import Path
from math import sin, pi, isfinite


def ease(t, a, b):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def hold(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def read_lips(path):
    if not path:
        return None
    track = json.loads(Path(path).read_text())
    if track["fps"] != 24:
        raise ValueError("Expected 24 fps mouth envelopes")
    for name in ("mint", "amber"):
        values = track["speakers"][name]
        if len(values) != 720 or not all(isfinite(x) and 0 <= x <= 1 for x in values):
            raise ValueError(f"Invalid mouth envelope for {name}")
    return track["speakers"]


def mouth(t, kid, cues, lips):
    speaker = "mint" if kid else "amber"
    if lips is not None:
        return lips[speaker][min(719, max(0, round(t * 24)))]
    # Silent-caption rehearsal, with accents separated by rests.
    for q in cues:
        a, b = q["start"], q["end"]
        if q["speaker"] == speaker and a < t < b:
            u = (t - a) / (b - a)
            syllables = max(1, len(q["text"].split()) + 1)
            return (0.2 + 0.76 * sin(pi * u * syllables) ** 2) * hold(
                u, 0, 0.06, 0.83, 1
            )
    return 0


def expression(t, kid):
    # Eyes lead the head. Mint checks the light twice before meeting Amber's gaze.
    if kid:
        glance = (
            hold(t, 0.3, 0.8, 1.8, 2.2)
            + hold(t, 3.48, 3.77, 4.23, 4.69)
            + hold(t, 5.2, 5.9, 7.26, 7.85)
        )
        follow = ease(t, 9, 10.5)
        lift = ease(t, 20.33, 21.68)
        tilt = (
            -0.09
            + 0.39 * glance
            - 0.12 * lift
            + 0.15 * hold(t, 19.4, 19.9, 20.21, 20.7)
        )
        turn = -0.12 + 0.3 * glance + 0.49 * follow - 0.71 * lift
        cant = 0.16 * hold(t, 2.4, 3.56, 4.36, 5.1) - 0.09 * hold(t, 19.5, 20.2, 21, 22)
        gaze = -0.037 + 0.03 * glance + 0.078 * follow - 0.079 * lift
        up = 0.019 - 0.054 * glance + 0.009 * lift
        worry = 0.44 + 0.56 * hold(t, 2.6, 3.22, 4.82, 5.7) - 0.39 * ease(t, 20, 21)
        smile = 0.6 * hold(t, 7, 7.5, 8, 8.41) + 0.95 * ease(t, 21.2, 22.4)
        blinks = (1.92, 3.56, 5.38, 7.52, 10.7, 14.58, 17.36, 19.89, 22.9, 25.8)
    else:
        glance = hold(t, 0.1, 0.56, 1.22, 1.8) + hold(t, 4.8, 5.84, 6.46, 7.11)
        sprint = hold(t, 8.05, 9.24, 16.9, 18.27)
        impact = hold(t, 16.7, 17.18, 17.5, 18.6)
        relief = hold(t, 26.1, 26.64, 26.93, 27.72)
        tilt = (
            0.11
            + 0.27 * glance
            - 0.33 * sprint
            + 0.21 * impact
            - 0.12 * ease(t, 18, 19.7)
            + 0.18 * relief
            - 0.08 * ease(t, 27, 28)
        )
        turn = (
            0.14
            - 0.28 * glance
            - 0.23 * sprint
            - 0.54 * hold(t, 17.7, 18.8, 24.4, 26)
            - 0.08 * ease(t, 26, 29)
        )
        cant = -0.12 * hold(t, 6.3, 7.28, 7.6, 8.1) + 0.115 * ease(t, 27.4, 28.9)
        gaze = (
            0.033
            - 0.045 * glance
            - 0.066 * ease(t, 17.6, 18.36)
            + 0.02 * ease(t, 27.6, 28.6)
        )
        up = (
            -0.014
            - 0.022 * glance
            + 0.024 * sprint
            + 0.04 * ease(t, 18, 19.7)
            - 0.032 * relief
        )
        worry = 0.38 - 0.98 * sprint + 0.5 * impact - 0.42 * ease(t, 26.2, 27.62)
        smile = 0.76 * hold(t, 5.5, 6.2, 7.83, 8.26) + ease(t, 26.58, 27.82)
        blinks = (
            1.32,
            4.14,
            5.58,
            8.13,
            10.89,
            13.48,
            17.23,
            18.57,
            23.1,
            26.66,
            29.34,
        )
    closed = max(hold(t, b - 0.1, b - 0.016, b + 0.028, b + 0.143) for b in blinks)
    if not kid:
        closed = max(closed, hold(t, 16.97, 17.07, 17.44, 17.71))
    return tilt, turn, cant, gaze, up, worry, smile, closed


def knee_or_elbow(start, end, pole, length):
    """Bend the two equal links toward a preferred plane, extending at reach."""
    import numpy as np

    axis = end - start
    d = np.linalg.norm(axis)
    axis /= max(1e-7, d)
    bend = pole - np.dot(axis, pole) * axis
    offset = max(0, length**2 - 0.25 * d * d) ** 0.5
    return (start + end) * 0.5 + bend * offset / max(1e-7, np.linalg.norm(bend))
