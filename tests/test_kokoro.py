"""No speech package, network access, weights or native Apple hardware required."""

import json
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

from tools.voiced import produce, ROOT
from voice import CAST, align, generate


class KokoroAdapter(unittest.TestCase):
    def test_unavailable_platform(self):
        with patch("voice.platform.system", return_value="Linux"):
            with self.assertRaisesRegex(RuntimeError, "Apple Silicon"):
                generate({}, None, None)

    def test_mock_synthesis_retry_and_handoff(self):
        # Exercise the adapter contract only. A deterministic audio fixture
        # stands in for the result of model.generate, never a voice inference.
        story = json.loads((ROOT / "story.json").read_text())
        calls = []

        def fixture(text, voice, lang_code, speed):
            calls.append((voice, lang_code, speed))
            n = 96000 if len(calls) == 1 else 12000
            return [
                types.SimpleNamespace(audio=np.tile([0.02, 0.07, -0.08, 0], n // 4))
            ]

        model = types.SimpleNamespace(sample_rate=24000, generate=fixture)
        load = Mock(return_value=model)
        modules = {"mlx_audio.tts.utils": types.SimpleNamespace(load=load)}
        versions = {
            "mlx-audio": "0.6.13",
            "misaki": "0.9.4",
            "en-core-web-sm": "fixture",
        }
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("voice.platform.system", return_value="Darwin"),
            patch("voice.platform.machine", return_value="arm64"),
            patch("voice.version", side_effect=versions.__getitem__),
            patch("voice.stage_model"),
            patch.dict("sys.modules", modules),
            patch.dict("os.environ", {}),
        ):
            out = Path(tmp)
            generate(story, out, out / "takes")
            self.assertEqual(calls[1], (CAST["narrator"], "a", 1.12))
            self.assertEqual(
                [c[0] for c in calls[1:]], [CAST[q["speaker"]] for q in story["cues"]]
            )
            _, lip = align(story, out / "takes")
            self.assertGreater(max(lip["speakers"]["amber"]), 0)
            with patch("tools.voiced.subprocess.run") as run:
                produce(out, ROOT / "story.json", None, None, "160x90")
                self.assertEqual(run.call_count, 1)
                self.assertIn("--voices", run.call_args.args[0])
            (out / "takes/takes.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "another script"):
                produce(out, ROOT / "story.json", None, None, "160x90")
