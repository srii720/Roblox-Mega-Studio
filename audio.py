"""Render Borrowed Light's stereo effects, editable stems and caption tracks."""

import argparse
import json
import wave
from pathlib import Path

import numpy as np

RATE = 48000
SOURCE = Path(__file__).with_name("story.json")


def stamp(seconds):
    minutes, millis = divmod(round(seconds * 1000), 60000)
    return (
        f"{minutes // 60:02}:{minutes % 60:02}:{millis // 1000:02}.{millis % 1000:03}"
    )


def captions(story, out):
    previous = 0
    blocks = []
    for i, cue in enumerate(story["cues"], 1):
        start, end = cue["start"], cue["end"]
        if not previous <= start < end <= story["duration"]:
            raise ValueError(f"Invalid timing for cue {i}")
        previous = end
        if cue["speaker"] not in story["cast"] or not cue["text"].strip():
            raise ValueError(f"Invalid speaker or text in cue {i}")
        blocks.append((i, f"{stamp(start)} --> {stamp(end)}", cue["text"]))
    for ext, header in [("srt", ""), ("vtt", "WEBVTT\n\n")]:
        lines = []
        for i, times, text in blocks:
            if ext == "srt":
                times = times.replace(".", ",")
            lines.append(f"{i}\n{times}\n{text}\n\n")
        (out / f"subs.{ext}").write_text(header + "".join(lines), encoding="utf8")


def write_wav(path, data):
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", ""))
        wav.writeframes(np.rint(data * 32767).astype("<i2").tobytes())


class Track:
    def __init__(self, seconds, seed):
        self.data = np.zeros((RATE * seconds, 2), dtype=np.float32)
        self.rng = np.random.default_rng(seed)

    def hit(
        self, at, duration, gain, pan=0, *, band=0, pitch=None, attack=0.004, decay=5
    ):
        """Filtered noise or an exponential frequency sweep, with equal-power pan."""
        first = round(RATE * at)
        n = min(round(RATE * duration), len(self.data) - first)
        t = np.arange(n) / RATE
        if pitch:
            start, stop = pitch
            rate = np.log(stop / start) / duration
            signal = np.sin(2 * np.pi * start * np.expm1(t * rate) / rate)
        else:
            # Difference of moving averages removes DC and limits the noise band.
            samples = self.rng.standard_normal(n + 5 * band).cumsum()

            def smooth(k):
                return (samples[-n:] - samples[-n - k : -k]) / k

            signal = (smooth(band) - smooth(5 * band)) * np.sqrt(band)
        envelope = np.sin(np.minimum(t / attack, 1) * np.pi / 2) ** 2
        envelope *= np.exp(-decay * t / duration) * np.minimum((n / RATE - t) * 45, 1)
        angle = (np.asarray(pan) + 1) * np.pi / 4
        self.data[first : first + n] += (gain * envelope * signal)[:, None] * [
            np.cos(angle),
            np.sin(angle),
        ]


def render(out, source=SOURCE, voices=None):
    out.mkdir(parents=True, exist_ok=True)
    story = json.loads(source.read_text(encoding="utf8"))
    if story["duration"] != 30:
        raise ValueError("This effects timeline requires a 30-second edit")
    speech = {}
    if voices is not None:
        from voice import align

        speech, lip = align(story, voices)
        (out / "lip.json").write_text(json.dumps(lip))
    captions(story, out)
    air, foley, power = [Track(30, seed) for seed in range(3)]
    for side in [-1, 1]:
        air.hit(0, 30, 0.026, side, band=390, attack=0.4, decay=0)
        for at in [0, 4, 9, 13, 19, 24]:
            air.hit(at, 6, 0.018, side, band=48, attack=2, decay=1.8)
    # Rooftop relay and a passing turbine.
    for at in [0.15, 0.28, 2.8, 6, 20]:
        foley.hit(at, 0.24, 0.19, -0.3, band=12)
        foley.hit(at + 0.025, 0.28, 0.09, 0.3, pitch=(430, 155))
    air.hit(0.1, 4, 0.11, -0.45, pitch=(135, 61), attack=0.8, decay=2)
    # Cloth, palm contact and the transfer pulse.
    for at in [4.8, 5.6, 8.55, 16.68, 19.57, 26.12]:
        foley.hit(at, 0.51, 0.055, 0.25, band=8, attack=0.14)
    foley.hit(6, 0.21, 0.25, band=29)
    for at in [5.6, 19.9]:
        power.hit(at, 1.6, 0.15, pitch=(205, 1850), attack=0.42, decay=2.5)
        power.hit(at + 0.4, 1.7, 0.3, pitch=(120, 41))
        power.hit(at + 0.4, 1.4, 0.09, band=6)
    for i in range(16):
        at = 9 + i / 4
        side = 0.18 * (-1) ** i
        foley.hit(at - 0.08, 0.18, 0.035, side, band=9, attack=0.055)
        foley.hit(at, 0.18, 0.18, side, band=41)
        foley.hit(at, 0.21, 0.28, side, pitch=(135 + side * 80, 44))
    for side in [-1, 1]:
        air.hit(12.45, 2.55, 0.23, side, band=164, attack=0.58, decay=3)
        air.hit(14, 3, 0.14, side, band=60, attack=2.88, decay=1)
    foley.hit(17, 1.4, 0.75, pitch=(108, 29))
    foley.hit(17, 0.65, 0.36, band=65)
    for at in [17.06, 17.1, 17.21, 17.38]:
        foley.hit(at, 0.13, 0.11, band=8)
    # Propagating electrical switch clicks, bright sparks and sub-bass swell.
    power.hit(21.2, 6.2, 0.49, pitch=(41, 86), attack=1, decay=3)
    for i in range(90):
        at = 22 + i / 22
        side = power.rng.uniform(-1, 1)
        power.hit(at, 0.18, 0.072, side, band=10)
        power.hit(at, 1.5, 0.037, side, pitch=(power.rng.uniform(700, 2200), 410))
    power.hit(22, 5, 0.16, band=90, attack=0.2, decay=2.3)
    air.data[round(17.6 * RATE) : 19 * RATE] *= 0.09
    stems = {"ambience": air.data, "foley": foley.data, "power": power.data}
    if speech:
        for track in stems.values():
            track *= 0.5
        stems.update(speech)
    stems["mix"] = sum(stems.values())
    gain = 0.86 / max(np.abs(x).max() for x in stems.values())
    for name, data in stems.items():
        write_wav(out / f"{name}.wav", gain * data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--story", type=Path, default=SOURCE)
    parser.add_argument("--voices", type=Path)
    args = parser.parse_args()
    render(args.out, args.story, args.voices)
