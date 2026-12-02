import json
import os
import tempfile
import unittest
from unittest import mock

import cv2
from PIL import Image

from forgotten_cities_catalog import (
    CURATED_CITIES,
    _synthesize_infinite_city,
    build_city_youtube_metadata,
    generate_city_longform_acts,
    pick_next_city,
)
from forgotten_cities_renderer import (
    compute_city_beat_schedule,
    fetch_city_archive_plates,
    fetch_city_video_clips,
    render_city_longform_16x9,
    render_city_thumbnail_16x9,
)
from character_renderer_v24 import MONTAGE_TEMPLATES_20
from voice_sfx_v22 import mix_supernova_voice_and_sfx, synthesize_noir_documentary_soundscape


class ForgottenCitiesCatalogTests(unittest.TestCase):
    def test_curated_cities_are_unique_and_well_formed(self):
        self.assertGreaterEqual(len(CURATED_CITIES), 24)
        ids = [c["id"] for c in CURATED_CITIES]
        self.assertEqual(len(ids), len(set(ids)))
        for c in CURATED_CITIES:
            self.assertEqual(len(c["timeline_beats"]), 6)
            self.assertEqual(len(c["stats_dossier"]), 3)
            self.assertGreaterEqual(len(c["wikimedia_queries"]), 4)
            self.assertGreaterEqual(len(c["wikipedia_titles"]), 1)
            self.assertTrue(c["coordinates"])

    def test_full_longform_script_is_calm_clean_and_15_to_45_min_scale(self):
        c = pick_next_city(force_id="hashima_island_gunkanjima_1890_1974")
        with mock.patch("forgotten_cities_catalog._llm_generate", return_value=None):
            acts = generate_city_longform_acts(c, demo_fast=False, target_minutes=22.0)
            acts_long = generate_city_longform_acts(c, demo_fast=False, target_minutes=30.0)
        self.assertEqual(len(acts), 12)
        total_words = sum(len(a["text"].split()) for a in acts)
        self.assertGreaterEqual(total_words, 2000)
        self.assertGreater(sum(len(a["text"].split()) for a in acts_long), total_words)
        for a in acts:
            self.assertNotIn("[", a["text"])
            self.assertNotIn("*", a["text"])

    def test_infinite_city_discovery_never_repeats_when_offline(self):
        published = {f"longform:{c['id']}" for c in CURATED_CITIES}
        with mock.patch("forgotten_cities_catalog._llm_generate", return_value=None), \
             mock.patch("forgotten_cities_catalog._wiki_discover_new_city", return_value=None), \
             mock.patch("forgotten_cities_catalog._wiki_city_summary", return_value=None):
            c1 = _synthesize_infinite_city(published)
            published.add(f"longform:{c1['id']}")
            c2 = _synthesize_infinite_city(published)
        self.assertNotEqual(c1["id"], c2["id"])
        self.assertNotEqual(c1["name"], c2["name"])


class ForgottenCitiesRendererTests(unittest.TestCase):
    def test_thumbnail_and_1920x1080_video_with_30_photos_10_clips_and_filigrane(self):
        c = pick_next_city(force_id="kolmanskop_namibia_1908_1956")
        with tempfile.TemporaryDirectory() as td:
            plates = fetch_city_archive_plates(c, cache_dir=td, target_count=30)
            clips = fetch_city_video_clips(c, cache_dir=td, target_count=10)
            self.assertGreaterEqual(len(plates), 30)
            self.assertGreaterEqual(len(clips), 10)

            thumb_jpg = os.path.join(td, "thumb.jpg")
            render_city_thumbnail_16x9(c, thumb_jpg, cache_dir=td, montage_template=MONTAGE_TEMPLATES_20[1], plates=plates)
            self.assertTrue(os.path.isfile(thumb_jpg))
            with Image.open(thumb_jpg) as im:
                self.assertEqual(im.size, (1280, 720))

            act_spans = [
                {"act_id": 0, "label": "COORDINATES & SILENCE", "year": "26.7042° S", "scene_type": "aerial_satellite_plate", "start": 0.0, "end": 1.6},
                {"act_id": 1, "label": "BEFORE & AFTER EVIDENCE", "year": "1920s vs NOW", "scene_type": "split_before_after", "start": 1.6, "end": 3.2},
            ]
            words = [
                {"word": "Sand", "start": 0.1, "end": 0.4},
                {"word": "entered.", "start": 0.45, "end": 0.85},
                {"word": "Doors", "start": 0.9, "end": 1.25},
                {"word": "stayed.", "start": 1.3, "end": 1.55},
                {"word": "Then", "start": 1.7, "end": 2.0},
                {"word": "versus", "start": 2.05, "end": 2.45},
                {"word": "now.", "start": 2.5, "end": 2.95},
            ]
            beats = compute_city_beat_schedule(act_spans, words, plates_count=len(plates), total_dur=3.2, video_clips_count=len(clips))
            self.assertGreaterEqual(len(beats), 2)
            self.assertEqual(beats[0]["start"], 0.0)
            self.assertEqual(beats[-1]["end"], 3.2)
            self.assertTrue(any(b["clip_idx"] >= 0 for b in beats))
            for b in beats:
                self.assertLess(b["start"], b["end"])

            sfx_wav = os.path.join(td, "sfx.wav")
            m4a = os.path.join(td, "mix.m4a")
            synthesize_noir_documentary_soundscape(3.2, [1.6], 2.5, sfx_wav)
            mix_supernova_voice_and_sfx(sfx_wav, sfx_wav, m4a, 3.2)

            out_mp4 = os.path.join(td, "fca_test.mp4")
            render_city_longform_16x9(
                c, act_spans, words, m4a, 3.2, out_mp4, fps=12, cache_dir=td,
                montage_template=MONTAGE_TEMPLATES_20[5], plates=plates, video_clips=clips
            )
            self.assertTrue(os.path.isfile(out_mp4))
            cap = cv2.VideoCapture(out_mp4)
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            cap.release()
            self.assertEqual((w, h), (1920, 1080))

            meta = build_city_youtube_metadata(c, act_spans)
            self.assertLessEqual(len(meta["title"]), 76)
            self.assertIn("CHAPTERS:", meta["description"])


if __name__ == "__main__":
    unittest.main()
