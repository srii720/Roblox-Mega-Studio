import json
import shutil
import sys
import tempfile
import wave
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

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
            work = out / "work"
            work.mkdir()
            studio.run(sys.executable, studio.ROOT / "audio.py", work)
            studio.export(out, state, work)
            self.assertEqual(state["qa"]["frames"], 720)
            self.assertEqual(
                state["outputs"]["film.mp4"], studio.digest(out / "film.mp4")
            )

    def test_resume(self):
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

    def test_voice_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            story = {
                "duration": 30,
                "cues": [{"id": "../private", "start": 0, "end": 1}],
            }
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                studio.prepare_voices(directory, None, story, directory)
            story["cues"][0]["id"] = "clean"
            with self.assertRaisesRegex(ValueError, "regular local"):
                studio.prepare_voices(directory, None, story, directory)
            (directory / "clean.wav").symlink_to(studio.ROOT / "story.json")
            with self.assertRaisesRegex(ValueError, "regular local"):
                studio.prepare_voices(directory, None, story, directory)

    def test_edited_line_requires_a_new_take(self):
        prior = {
            "voice_inputs": {"gift.wav": "one"},
            "cues": [{"id": "gift", "text": "Hello.", "speaker": "mint"}],
        }
        for edit in ({"text": "Goodbye."}, {"speaker": "amber"}):
            state = {
                "voice_inputs": {"gift.wav": "one"},
                "cues": [{**prior["cues"][0], **edit}],
            }
            with self.assertRaisesRegex(ValueError, "Stale voice"):
                studio.check_reused_takes(prior, state)
            state["voice_inputs"]["gift.wav"] = "two"
            studio.check_reused_takes(prior, state)

    def test_voice_resume(self):
        story = studio.ROOT / "story.json"

        def fixture(command, script, start, end, width, height, target, env):
            self.assertEqual(env.get("STUDIO_LIP"), str(lip))
            target.write_bytes(b"fixture")

        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(studio, "run", side_effect=fixture) as job,
            patch.object(studio, "probe"),
        ):
            out = Path(directory)
            lip = out / "lip.json"
            lip.write_text("{}")
            state = {"screenplay_sha256": studio.digest(story)}
            for take, count in [("A", 1), ("A", 1), ("B", 2)]:
                state["voice_inputs"] = {"gift.wav": take}
                studio.render_shots(out, [160, 90], [1], None, state, story, lip)
                self.assertEqual(job.call_count, count)
            with self.assertRaisesRegex(ValueError, "--voices"):
                studio.render_shots(
                    out,
                    [160, 90],
                    [1],
                    None,
                    {"screenplay_sha256": studio.digest(story)},
                    story,
                )

    def test_voiced_cli(self):
        import voice

        # PCM test pulses verify timing and routing without a speech model.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            voices = root / "voices"
            voices.mkdir()
            out = root / "film"
            story = json.loads((studio.ROOT / "story.json").read_text())
            (voices / "takes.json").write_text(json.dumps(voice.manifest(story)))
            data = (np.sin(np.arange(12000) * 0.095) * 6000).astype("<i2")
            data[:2400] = 0
            for cue in story["cues"]:
                with wave.open(str(voices / (cue["id"] + ".wav")), "wb") as wav:
                    wav.setparams((1, 2, 24000, 0, "NONE", ""))
                    wav.writeframes(data.tobytes())

            # Replace only the GPU stage. Run real WAV analysis, muxing, decoding and QA.
            execute = studio.run

            def run(command, script, *args, **kwargs):
                if script != studio.ROOT / "render.py":
                    return execute(command, script, *args, **kwargs)
                start, end, width, height, target = args
                lip = json.loads(Path(kwargs["env"]["STUDIO_LIP"]).read_text())
                for speaker in ("mint", "amber"):
                    self.assertGreater(max(lip["speakers"][speaker]), 0)
                length = (int(end) - int(start)) // studio.FPS
                clip = root / f"fixture{length}.mp4"
                if not clip.exists():
                    execute(
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "lavfi",
                        "-i",
                        f"testsrc2=s={width}x{height}:r=24:d={length}",
                        "-c:v",
                        "libx264",
                        "-threads",
                        "1",
                        clip,
                    )
                shutil.copyfile(clip, target)

            argv = [
                "studio.py",
                "render",
                "--size",
                "128x72",
                "--voices",
                str(voices),
                "--out",
                str(out),
            ]
            with (
                patch.object(studio, "run", side_effect=run),
                patch.object(sys, "argv", argv),
            ):
                studio.main()
            manifest = json.loads((out / "handoff.json").read_text())
            self.assertEqual(
                manifest["inputs"]["voices/gift.wav"],
                studio.digest(voices / "gift.wav"),
            )
            self.assertEqual(
                manifest["inputs"]["voices/takes.json"],
                studio.digest(voices / "takes.json"),
            )
            for name in ("lip.json", "dialogue.wav", "narration.wav", "film.mp4"):
                self.assertEqual(manifest["outputs"][name], studio.digest(out / name))
            self.assertIn(
                "00:00:00,300 --> 00:00:00,700", (out / "subs.srt").read_text()
            )
