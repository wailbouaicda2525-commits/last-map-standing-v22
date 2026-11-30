import unittest

import numpy as np

from satellite_engine_v23 import compute_camera_matrix, get_satellite_atlas


class MobileMapFramingTests(unittest.TestCase):
    def test_every_short_arena_fits_inside_phone_safe_margin(self):
        margin = 48
        for arena in ("world", "us_states", "europe", "americas"):
            with self.subTest(arena=arena):
                atlas = get_satellite_atlas(arena)
                matrix, _, _ = compute_camera_matrix(
                    atlas,
                    1080,
                    1920,
                    (atlas.W * 0.15, atlas.H * 0.85),
                    1.0,
                    fit_mode="contain",
                    safe_margin_px=margin,
                )
                corners = np.array(
                    [[0.0, 0.0], [atlas.W, 0.0], [atlas.W, atlas.H], [0.0, atlas.H]],
                    dtype=np.float32,
                )
                x = corners[:, 0] * matrix[0, 0] + matrix[0, 2]
                y = corners[:, 1] * matrix[1, 1] + matrix[1, 2]
                self.assertGreaterEqual(float(x.min()), margin - 1.1)
                self.assertLessEqual(float(x.max()), 1080 - margin + 1.1)
                self.assertGreaterEqual(float(y.min()), margin - 1.1)
                self.assertLessEqual(float(y.max()), 1920 - margin + 1.1)

    def test_contain_ignores_off_center_focus_when_complete_map_fits(self):
        atlas = get_satellite_atlas("world")
        matrix, _, clamped = compute_camera_matrix(
            atlas,
            1080,
            1920,
            (0.0, 0.0),
            1.0,
            fit_mode="contain",
            safe_margin_px=48,
        )
        self.assertAlmostEqual(clamped[0], atlas.W * 0.5, places=3)
        self.assertAlmostEqual(clamped[1], atlas.H * 0.5, places=3)
        self.assertGreater(matrix[0, 2], 40.0)

    def test_default_cover_mode_remains_original_longform_behavior(self):
        atlas = get_satellite_atlas("world")
        focus = (atlas.W * 0.5, atlas.H * 0.5)
        matrix, scale, _ = compute_camera_matrix(atlas, 1920, 1080, focus, 1.0)
        expected = max(1920 / atlas.W, 1080 / atlas.H)
        self.assertAlmostEqual(scale, expected, places=7)
        self.assertAlmostEqual(matrix[0, 0], expected, places=7)
        self.assertAlmostEqual(matrix[1, 1], expected, places=7)


if __name__ == "__main__":
    unittest.main()
