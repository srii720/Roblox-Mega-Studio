import json
import tempfile
import unittest
from pathlib import Path

import studio


class StudioTests(unittest.TestCase):
    def test_skill_parity(self):
        for folder in (".agents", ".claude"):
            self.assertEqual(
                (studio.ROOT / "SKILL.md").read_bytes(),
                (studio.ROOT / folder / "skills/rooftop-film/SKILL.md").read_bytes(),
            )

    def test_continuity(self):
        story = json.loads((studio.ROOT / "story.json").read_text())
        studio.validate(story)
        story["cues"][1]["start"] = 0
        with self.assertRaises(ValueError):
            studio.validate(story)
        story["cast"].pop("mint")
        with self.assertRaisesRegex(ValueError, "Amber"):
            studio.validate(story)

    def test_timeline(self):
        self.assertEqual(
            [n * studio.FPS for n in studio.CUTS],
            [0, 72, 144, 216, 312, 408, 480, 528, 624, 720],
        )
        self.assertEqual(studio.dimensions("720x1280"), [720, 1280])
        for bad in ("129x320", "9000x9000", "-1x2", "128x128;"):
            with self.assertRaises(ValueError):
                studio.dimensions(bad)

    def test_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "file"
            studio.save(path, {"version": 1})
            record = {"key": "abc", "sha256": studio.digest(path)}
            self.assertTrue(studio.cache_valid(path, record, "abc"))
            self.assertFalse(studio.cache_valid(path, record, "other"))
            path.write_bytes(b"corrupt")
            self.assertFalse(studio.cache_valid(path, record, "abc"))

    def test_drift(self):
        with self.assertRaisesRegex(ValueError, "shifted"):
            studio.verify_captions(
                "00:00:01,005 --> 00:00:02,000", "00:00:01,000 --> 00:00:02,000"
            )

    def test_export(self):
        # Exercise the real container, AAC, captions and decode checks on a small fixture.
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            studio.run(
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=s=128x72:r=24:d=3",
                "-c:v",
                "libx264",
                "-threads",
                "1",
                out / "fixture.mp4",
            )
            state = {
                "shots": {
                    str(i): {"status": "ready", "file": "fixture.mp4"}
                    for i in range(10)
                }
            }
            studio.export(out, state, studio.ROOT / "story.json")
            self.assertEqual(state["qa"]["frames"], 720)
            self.assertEqual(
                state["outputs"]["film.mp4"], studio.digest(out / "film.mp4")
            )

    def test_resume(self):
        from unittest.mock import patch

        story = studio.ROOT / "story.json"

        def fixture(command, script, start, end, width, height, target, **kwargs):
            target.write_bytes(b"sample")

        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(studio, "run", side_effect=fixture) as job,
            patch.object(studio, "probe"),
        ):
            out = Path(folder)
            state = {"screenplay_sha256": studio.digest(story)}
            for force, count in [(None, 1), (None, 1), (1, 2)]:
                studio.render_shots(out, [160, 90], [1], force, state, story)
                self.assertEqual(job.call_count, count)
                self.assertEqual(state["shots"]["s02"]["status"], "pending")
            (out / "s01.mp4").write_bytes(b"bad")
            studio.render_shots(out, [160, 90], [1], None, state, story)
            self.assertEqual(job.call_count, 3)
