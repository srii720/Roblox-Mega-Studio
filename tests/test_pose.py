import unittest
import numpy as np

from render import actor, ease, pose


class MotionTests(unittest.TestCase):
    def test_jump(self):
        self.assertEqual([ease(t, 0, 1) for t in (-1, 0, 0.5, 1, 2)], [0, 0, 0.5, 1, 1])
        x, y, run, bend = np.array([pose(i / 24) for i in range(720)]).T
        self.assertTrue((np.diff(x) >= 0).all())
        self.assertTrue((y >= 0).all())
        self.assertEqual(y.argmax(), 15 * 24)
        self.assertEqual(y[17 * 24], 0)
        self.assertEqual(run[11 * 24], 1)
        self.assertGreater(bend[17 * 24 + 6], 0.2)

    def test_palm_contact(self):
        for i in range(144, 170):
            hands = [actor(lambda *args: None, i / 24, kid) for kid in (True, False)]
            self.assertLess(np.linalg.norm(hands[1] - hands[0]), 0.30)
            self.assertGreater(np.linalg.norm(hands[1] - hands[0]), 0.16)
