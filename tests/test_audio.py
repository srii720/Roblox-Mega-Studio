import json
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from audio import RATE, SOURCE, Track, captions, render, stamp


class AudioTest(unittest.TestCase):
    def test_edit_points(self):
        self.assertEqual("00:01:00.000", stamp(59.9999))
        story = json.loads(SOURCE.read_text())
        with TemporaryDirectory() as folder:
            out = Path(folder)
            captions(story, out)
            self.assertIn("00:00:00,200 --> 00:00:02,950", (out / "subs.srt").read_text())
            self.assertIn("00:00:00.200 --> 00:00:02.950", (out / "subs.vtt").read_text())
            for change in [{"start": 0}, {"end": 31}, {"speaker": "unknown"}]:
                story["cues"][-1].update(change)
                with self.assertRaises(ValueError):
                    captions(story, out)
                story = json.loads(SOURCE.read_text())

    def test_timed_foley(self):
        a, b = Track(1, 1), Track(1, 1)
        for track in (a, b):
            track.hit(.25, .35, .1, band=12)
        np.testing.assert_array_equal(a.data, b.data)
        self.assertFalse(a.data[:RATE // 4].any())
        self.assertTrue(a.data[RATE // 4:RATE // 2].any())

    def test_stem_reconstruction(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            render(out)

            def read(name):
                with wave.open(str(out / (name + ".wav"))) as wav:
                    self.assertEqual((RATE, 2, RATE * 30), (
                        wav.getframerate(), wav.getnchannels(), wav.getnframes()))
                    return np.frombuffer(wav.readframes(wav.getnframes()), "<i2").astype(np.int32)

            mix = read("mix")
            self.assertTrue(20000 < np.abs(mix).max() < 30000)
            stems = sum(read(name) for name in ("power", "foley", "ambience"))
            self.assertLessEqual(np.abs(stems - mix).max(), 2)
