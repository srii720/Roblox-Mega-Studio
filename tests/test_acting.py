import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from acting import expression, knee_or_elbow, mouth, read_lips
from render import R, actor, ease, lane_step


class PerformanceTests(unittest.TestCase):
    def test_plant_between_steps(self):
        for side, first in [(-1, 7.9), (1, 8.185)]:
            contacts = []
            for t in np.linspace(first + 0.285, first + 0.57, 8):
                base = np.array([-1.22, 0.0, 1.62 * ease(t, 7.9, 9.04)])
                root = R(0, 0.72 + (np.pi / 2 - 0.72) * ease(t, 8, 9.04))
                contacts.append(base + root @ lane_step(t, side, root, base))
            for contact in contacts:
                np.testing.assert_allclose(contact, contacts[0], atol=1e-8)
                self.assertAlmostEqual(contact[1], 0.14)

    def test_bend(self):
        for span in (0.1, 0.4, 0.75, 1.0):
            end = np.array([0.0, -span, 0.0])
            joint = knee_or_elbow(np.zeros(3), end, np.array([0.0, 0.0, 1.0]), 0.5)
            self.assertAlmostEqual(np.linalg.norm(joint), 0.5)
            self.assertAlmostEqual(np.linalg.norm(joint - end), 0.5)
            self.assertGreaterEqual(joint[2], 0)

    def test_acting_beats(self):
        self.assertLess(expression(3.18, True)[0], expression(4, True)[0])
        self.assertEqual(expression(17.27, False)[-1], 1)
        self.assertGreater(expression(28, False)[-2], expression(26, False)[-2])
        for t in (0, 1, 5, 6, 7, 8, 12.9, 13, 14, 16.9, 17, 19.8, 21, 24, 27):
            for kid in (True, False):

                def check(p, s, c, r):
                    self.assertTrue(np.isfinite(p).all())
                    self.assertTrue((s > 0).all())
                    self.assertAlmostEqual(np.linalg.det(r), 1)

                actor(check, t, kid)

    def test_lips_override_cue_animation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lip.json"
            frames = {
                "fps": 24,
                "speakers": {role: [0.0] * 720 for role in ["amber", "mint"]},
            }
            frames["speakers"]["mint"][80] = 0.843
            path.write_text(json.dumps(frames))
            track = read_lips(path)
            self.assertEqual(mouth(80 / 24, True, [], track), 0.843)
            self.assertEqual(mouth(80 / 24, False, [], track), 0)
            self.assertEqual(mouth(81 / 24, True, [], track), 0)
            frames["speakers"]["mint"][80] = 1.2
            path.write_text(json.dumps(frames))
            with self.assertRaises(ValueError):
                read_lips(path)
