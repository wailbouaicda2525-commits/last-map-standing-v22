import unittest

import numpy as np

from satellite_engine_v23 import (
    compute_camera_matrix,
    get_satellite_atlas,
    render_satellite_map_layer,
)
from renderer_v23_geocine import (
    _build_short_story_camera,
    _longform_hybrid_overview_reason,
    _sample_short_story_camera,
)
from scenario_engine_v22 import CURATED_SCENARIOS, simulate_scenario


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


class CleanSatelliteShortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenario = next(s for s in CURATED_SCENARIOS if s["id"] == "europe_zero_gas")
        cls.sim = simulate_scenario(cls.scenario)
        cls.atlas = get_satellite_atlas("europe")

    def test_story_camera_ends_on_episode_winner(self):
        keys = _build_short_story_camera(self.atlas, self.sim)
        focus, zoom, label = _sample_short_story_camera(keys, 1.0)
        expected = self.atlas.entities[self.sim["winner"]["name"]]["centroid_px"]
        self.assertEqual(label, self.sim["winner"]["name"])
        self.assertAlmostEqual(focus[0], expected[0], places=3)
        self.assertAlmostEqual(focus[1], expected[1], places=3)
        self.assertGreater(zoom, 1.0)

    def test_clean_story_cartography_renders_without_changing_neon_default(self):
        winner = self.sim["winner"]["name"]
        focus = self.atlas.entities[winner]["centroid_px"]
        frame, matrix, scale = render_satellite_map_layer(
            self.atlas, 180, 320, focus, 1.4,
            alive_set=set(), eliminated_set={self.sim["first_out"][0]["name"]},
            flashing_set={self.sim["runner_up"]["name"]}, winner_name=winner,
            visual_style="clean_story", vignette=False,
        )
        self.assertEqual(frame.shape, (320, 180, 3))
        self.assertEqual(matrix.shape, (2, 3))
        self.assertGreater(scale, 0.0)
        self.assertGreater(float(frame.std()), 8.0)


class LongformHybridCameraTests(unittest.TestCase):
    def test_hybrid_overview_beats_are_short_and_explicit(self):
        map_act = {"act_id": 2, "start": 100.0, "end": 160.0, "dur": 60.0, "scene_type": "map"}
        final_act = {"act_id": 5, "start": 200.0, "end": 300.0, "dur": 100.0, "scene_type": "vs_and_winner"}
        self.assertEqual(_longform_hybrid_overview_reason(2.0, 300.0, map_act), "OPENING OVERVIEW")
        self.assertEqual(_longform_hybrid_overview_reason(101.0, 300.0, map_act), "CHAPTER MAP RESET")
        self.assertEqual(_longform_hybrid_overview_reason(110.0, 300.0, map_act), "")
        self.assertEqual(_longform_hybrid_overview_reason(253.0, 300.0, final_act), "FINALISTS OVERVIEW")
        self.assertEqual(_longform_hybrid_overview_reason(294.0, 300.0, final_act), "FINAL MAP RECAP")


if __name__ == "__main__":
    unittest.main()
