import json
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from audio import SOURCE, render
from voice import align, read_take, stage_model, takes


def fixture(path):
    rng = np.random.default_rng(19)
    data = np.zeros(12000, dtype="<i2")
    data[2400:9600] = rng.integers(-8000, 8000, size=7200)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, 24000, 0, "NONE", ""))
        out.writeframes(data.tobytes())


class VoiceTest(unittest.TestCase):
    def test_voice_stems_and_alignment(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            out = path / "aligned"
            for _, name in takes(json.loads(SOURCE.read_text())):
                fixture(path / name)
            render(out, SOURCE, path)
            lip = json.loads((out / "lip.json").read_text())
            self.assertEqual(lip["fps"], 24)
            self.assertEqual(len(lip["speakers"]["mint"]), 720)
            self.assertGreater(lip["speakers"]["mint"][80], 0.5)
            self.assertEqual(lip["speakers"]["amber"][80], 0)
            self.assertIn(
                "00:00:00,300 --> 00:00:00,600", (out / "subs.srt").read_text()
            )
            for track, start in [("dialogue", 3.3), ("narration", 0.35)]:
                with wave.open(str(out / (track + ".wav"))) as wav:
                    wav.setpos(round(start * 48000))
                    self.assertTrue(any(wav.readframes(100)))

    def test_untrusted_inputs(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "call.wav"
            fixture(path)
            with self.assertRaisesRegex(ValueError, "Take must"):
                read_take(path, 10000)
            link = root / "shadow.wav"
            link.symlink_to(path)
            with self.assertRaisesRegex(ValueError, "regular"):
                read_take(link, 24000)
            (root / "config.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "snapshot"):
                stage_model(root, root / "copy")
            story = json.loads(SOURCE.read_text())
            (root / "takes.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Stale"):
                align(story, root)
            for value in ["../escape", "last"]:
                story["cues"][0]["id"] = value
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    list(takes(story))
