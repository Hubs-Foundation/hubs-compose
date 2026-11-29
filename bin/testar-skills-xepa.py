#!/usr/bin/env python3
"""Checks the skate fixed-step and emissive-pulse contracts against the client source."""

import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOTION = (ROOT / "services/hubs/src/utils/xepa-skate-motion.js").read_text(encoding="utf-8")
PULSE = (ROOT / "services/hubs/src/utils/xepa-emissive-pulse.js").read_text(encoding="utf-8")
SESSION = (ROOT / "services/hubs/src/utils/xepa-skate-session.js").read_text(encoding="utf-8")
CAMERA = (ROOT / "services/hubs/src/systems/camera-system.js").read_text(encoding="utf-8")
ATMOS = (ROOT / "services/hubs/src/utils/atmospheric-rendering.js").read_text(encoding="utf-8")

FIXED = 1 / 60
MAX_STEPS = 4
MAX_FRAME = 0.05


def skate_substeps(seconds):
    clamped = min(max(seconds, 0), MAX_FRAME)
    if clamped == 0:
        return 1, 0
    count = min(MAX_STEPS, max(1, math.ceil(clamped / FIXED - 1e-6)))
    return count, clamped / count


class SkateContracts(unittest.TestCase):
    def test_source_exports_the_same_limits(self):
        self.assertIn("export const SKATE_FIXED_STEP = 1 / 60;", MOTION)
        self.assertIn("export const SKATE_MAX_SUBSTEPS = 4;", MOTION)
        self.assertIn("export const SKATE_LOOK_AHEAD = 0.4;", MOTION)
        self.assertIn("skateSubsteps(seconds)", SESSION)
        self.assertIn("SKATE_LOOK_AHEAD", CAMERA)
        self.assertIn("held(", SESSION)
        self.assertNotIn('keys.has("w")', SESSION)
        self.assertNotIn('keys.has("a")', SESSION)

    def test_sixty_hertz_stays_one_step(self):
        count, step = skate_substeps(1 / 60)
        self.assertEqual(count, 1)
        self.assertAlmostEqual(step, 1 / 60)

    def test_low_frame_splits_without_passing_the_cap(self):
        count, step = skate_substeps(0.05)
        self.assertEqual(count, 3)
        self.assertAlmostEqual(step * count, 0.05)
        count, _step = skate_substeps(1)
        self.assertEqual(count, 3)

    def test_pulse_is_opt_in_and_patches_one_include(self):
        self.assertIn('qsTruthy("xepaPulse")', PULSE)
        self.assertIn("#include <emissivemap_fragment>", PULSE)
        self.assertIn("totalEmissiveRadiance *=", PULSE)
        self.assertIn("emissivePulseEnabled()", ATMOS)
        self.assertIn("tickEmissivePulse", ATMOS)


if __name__ == "__main__":
    unittest.main()
