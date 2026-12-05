import json
import os
import tempfile
import unittest
from unittest import mock

import cv2
from PIL import Image

# Offline media: deterministic fallback plates/clips, no network in tests.
os.environ.setdefault("DOG_MEDIA_OFFLINE", "1")

from dog_catalog import (
    COMPARISONS,
    CURATED_DOGS,
    _launch_queue,
    build_dog_youtube_metadata,
    generate_dog_longform_acts,
    pick_next_dog,
)
from dog_renderer import (
    compute_dog_beat_schedule,
    fetch_dog_archive_plates,
    fetch_dog_video_clips,
    render_dog_longform_16x9,
    render_dog_thumbnail_16x9,
)
from voice_sfx_v22 import mix_supernova_voice_and_sfx, synthesize_noir_documentary_soundscape


class DogCatalogTests(unittest.TestCase):
    def test_curated_dogs_are_unique_and_well_formed(self):
        self.assertGreaterEqual(len(CURATED_DOGS), 24)
        ids = [d["id"] for d in CURATED_DOGS]
        self.assertEqual(len(ids), len(set(ids)))
        for d in CURATED_DOGS:
            self.assertEqual(len(d["timeline_beats"]), 6, d["id"])
            self.assertEqual(len(d["stats_dossier"]), 3, d["id"])
            self.assertGreaterEqual(len(d["wikimedia_queries"]), 4, d["id"])
            self.assertGreaterEqual(len(d["wikipedia_titles"]), 1, d["id"])
            self.assertTrue(d["lifespan"] and d["weight"] and d["origin"], d["id"])
            self.assertTrue(d["health_issues"] and d["traits"], d["id"])
            for key, val in d["scores"].items():
                self.assertTrue(1 <= int(val) <= 5, f"{d['id']}:{key}={val}")
            self.assertLessEqual(len(d["title_long"]), 76, d["id"])

    def test_exact_cat_channel_title_formulas_ported_to_dogs(self):
        # Real winners on @FactsaboutCatsVideos (checked 2026-12-05):
        # "Maine Coon Cat 101 - Watch This Before Getting One (Full Guide)"  4.7M views
        # "Must Watch BEFORE Getting a BENGAL CAT | Bengal Cat 101"          926K
        # "Ragdoll Cat 101 - Learn EVERYTHING About Them!"                   823K
        # "Siamese Cat 101 - Learn EVERYTHING About Them!"                   713K
        # "SIBERIAN Cat 101 - EVERYTHING You NEED To Know! | Cat Breeds 101" 366K
        # "Maine Coon Vs Norwegian Forest Cat - How To Identify Them"        735K
        titles = {d["id"]: d["title_long"] for d in CURATED_DOGS}
        self.assertEqual(
            titles["labrador_retriever"],
            "Labrador Retriever 101 - Watch This Before Getting One (Full Guide)",
        )
        self.assertTrue(titles["german_shepherd"].startswith("Must Watch BEFORE Getting a"))
        self.assertIn("| German Shepherd 101", titles["german_shepherd"])
        self.assertEqual(titles["golden_retriever"], "Golden Retriever 101 - Learn EVERYTHING About Them!")
        self.assertEqual(titles["french_bulldog"], "French Bulldog 101 - Learn EVERYTHING About Them!")
        # Rotated formulas must cover the remaining cat-channel patterns.
        joined = " ".join(titles.values())
        self.assertIn("EVERYTHING You NEED To Know!", joined)
        self.assertIn("WATCH THIS If You Want a", joined)
        self.assertIn("PUPPY! (Full Guide)", joined)
        self.assertTrue(any("How To Tell Them Apart" in c["title_long"] for c in COMPARISONS))

    def test_launch_queue_interleaves_versus_every_fourth_slot(self):
        q = _launch_queue()
        self.assertEqual(q[0]["episode_id"], "labrador_retriever")
        self.assertEqual(q[3]["episode_kind"], "versus")
        self.assertEqual(q[3]["episode_id"], "labrador_vs_golden")
        ids = [e["episode_id"] for e in q]
        self.assertEqual(len(ids), len(set(ids)))

    def test_pick_next_never_repeats_and_versus_comes_after_first_three_breeds(self):
        published = {
            "longform:labrador_retriever",
            "longform:german_shepherd",
            "longform:golden_retriever",
        }
        nxt = pick_next_dog(published_ids=published)
        self.assertEqual(nxt["episode_kind"], "versus")
        self.assertEqual(nxt["episode_id"], "labrador_vs_golden")
        published.add(f"longform:{nxt['episode_id']}")
        nxt2 = pick_next_dog(published_ids=published)
        self.assertEqual(nxt2["episode_id"], "french_bulldog")

    def test_force_pick_by_name_and_comparison_id(self):
        by_name = pick_next_dog(force_id="Labrador Retriever", published_ids=set())
        self.assertEqual(by_name["id"], "labrador_retriever")
        vs = pick_next_dog(force_id="labrador_vs_golden", published_ids=set())
        self.assertEqual(vs["episode_kind"], "versus")
        self.assertIsNotNone(vs["rival"])

    def test_full_longform_script_scales_with_target_minutes(self):
        ep = pick_next_dog(force_id="labrador_retriever", published_ids=set())
        with mock.patch("dog_catalog._llm_generate", return_value=None):
            acts = generate_dog_longform_acts(ep, demo_fast=False, target_minutes=22.0)
            acts_long = generate_dog_longform_acts(ep, demo_fast=False, target_minutes=30.0)
            acts_default = generate_dog_longform_acts(ep, demo_fast=False)
        self.assertEqual(len(acts), 12)
        total = sum(len(a["text"].split()) for a in acts)
        self.assertGreaterEqual(total, 2000)
        self.assertGreater(sum(len(a["text"].split()) for a in acts_long), total)
        # Default dog-101 runtime mirrors the cat guides (9:26-11:48 -> ~1,200+ words).
        self.assertGreaterEqual(sum(len(a["text"].split()) for a in acts_default), 1200)
        for a in acts:
            self.assertNotIn("[", a["text"])
            self.assertNotIn("*", a["text"])

    def test_demo_fast_script_uses_six_breed_beats(self):
        ep = pick_next_dog(force_id="golden_retriever", published_ids=set())
        acts = generate_dog_longform_acts(ep, demo_fast=True)
        self.assertEqual(len(acts), 6)
        self.assertIn("Golden", acts[0]["text"] + acts[1]["text"] + acts[2]["text"])

    def test_versus_script_compares_both_breeds(self):
        ep = pick_next_dog(force_id="labrador_vs_golden", published_ids=set())
        with mock.patch("dog_catalog._llm_generate", return_value=None):
            acts = generate_dog_longform_acts(ep, demo_fast=False, target_minutes=18.0)
        joined = " ".join(a["text"] for a in acts)
        self.assertIn("Golden Retriever", joined)
        self.assertIn("Labrador", joined)
        self.assertIn("versus", joined.lower())

    def test_metadata_mirrors_cat_channel_description(self):
        ep = pick_next_dog(force_id="german_shepherd", published_ids=set())
        spans = [
            {"label": "01 // WATCH BEFORE YOU BUY", "start": 0.0},
            {"label": "02 // ORIGINS & HISTORY", "start": 65.0},
        ]
        meta = build_dog_youtube_metadata(ep, spans)
        self.assertLessEqual(len(meta["title"]), 76)
        # Cat description opens with: "Are Maine Coon cats expensive? How much do ... live?"
        self.assertTrue(meta["description"].startswith("Are German Shepherds expensive?"))
        self.assertIn("CHAPTERS:", meta["description"])
        self.assertIn("BREED DOSSIER:", meta["description"])
        self.assertIn("Watch this also:", meta["description"])
        self.assertIn("Disclaimer:", meta["description"])
        self.assertTrue(any("before getting a german shepherd" in t for t in meta["tags"]))


class DogRendererTests(unittest.TestCase):
    def test_thumbnail_and_1920x1080_video_offline(self):
        ep = pick_next_dog(force_id="labrador_retriever", published_ids=set())
        with tempfile.TemporaryDirectory() as td:
            plates = fetch_dog_archive_plates(ep, cache_dir=td, target_count=30)
            clips = fetch_dog_video_clips(ep, cache_dir=td, target_count=10)
            self.assertGreaterEqual(len(plates), 30)
            self.assertGreaterEqual(len(clips), 10)

            thumb_jpg = os.path.join(td, "thumb.jpg")
            render_dog_thumbnail_16x9(ep, thumb_jpg, cache_dir=td, plates=plates)
            self.assertTrue(os.path.isfile(thumb_jpg))
            with Image.open(thumb_jpg) as im:
                self.assertEqual(im.size, (1280, 720))

            vs = pick_next_dog(force_id="labrador_vs_golden", published_ids=set())
            vs_thumb = os.path.join(td, "thumb_vs.jpg")
            render_dog_thumbnail_16x9(vs, vs_thumb, cache_dir=td, plates=plates)
            with Image.open(vs_thumb) as im:
                self.assertEqual(im.size, (1280, 720))

            act_spans = [
                {"act_id": 0, "label": "01 // WATCH BEFORE YOU BUY", "year": "COLD OPEN", "scene_type": "hero_portrait", "start": 0.0, "end": 1.6},
                {"act_id": 1, "label": "02 // ORIGINS & HISTORY", "year": "CANADA", "scene_type": "editorial_dossier", "start": 1.6, "end": 3.2},
            ]
            words = [
                {"word": "Watch", "start": 0.1, "end": 0.3},
                {"word": "before", "start": 0.3, "end": 0.5},
                {"word": "you", "start": 0.5, "end": 0.65},
                {"word": "buy.", "start": 0.65, "end": 0.9},
                {"word": "Labs", "start": 1.7, "end": 1.9},
                {"word": "love", "start": 1.9, "end": 2.1},
                {"word": "water.", "start": 2.1, "end": 2.5},
            ]
            beats = compute_dog_beat_schedule(act_spans, words, plates_count=len(plates), total_dur=3.2, video_clips_count=len(clips))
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

            out_mp4 = os.path.join(td, "dog_test.mp4")
            render_dog_longform_16x9(
                ep, act_spans, words, m4a, 3.2, out_mp4, fps=12, cache_dir=td,
                plates=plates, video_clips=clips,
            )
            self.assertTrue(os.path.isfile(out_mp4))
            cap = cv2.VideoCapture(out_mp4)
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            cap.release()
            self.assertEqual((w, h), (1920, 1080))


class DogChannelConfigTests(unittest.TestCase):
    def test_longform_defaults_to_dogs_with_pets_category(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "channel_config.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        self.assertEqual(cfg["longform_topic"], "dogs")
        dog = cfg["dog_longform"]
        self.assertEqual(dog["channel_name"], "Facts about Dogs")
        self.assertEqual(dog["handle"], "@FactsAboutDogsVideos")
        self.assertEqual(dog["category_id"], "15")  # YouTube Pets & Animals (same as cat channel)
        self.assertIn("#Dogs101", dog["long_hashtags"])
        self.assertTrue(dog["default_tags"])

    def test_run_daily_exposes_dog_longform_dispatcher(self):
        from run_daily_v22 import run_dog_longform, run_longform
        self.assertTrue(callable(run_dog_longform))
        self.assertTrue(callable(run_longform))


if __name__ == "__main__":
    unittest.main()
