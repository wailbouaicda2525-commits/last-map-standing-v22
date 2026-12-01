import os
import tempfile
import unittest
import wave

import cv2
import numpy as np
from PIL import Image

from character_catalog_v24 import (
    CURATED_CHARACTERS,
    build_character_tiktok_caption,
    generate_character_65s_script,
    pick_next_character,
)
from character_renderer_v24 import (
    compute_synced_beat_schedule,
    fetch_character_archive_plates,
    render_character_9x16,
    render_character_cover_9x16,
)
from voice_sfx_v22 import get_audio_duration, mix_supernova_voice_and_sfx, synthesize_noir_documentary_soundscape


class CharacterCatalogTests(unittest.TestCase):
    def test_hitler_is_first_curated_character_and_non_empty(self):
        ch = pick_next_character(force_id="hitler_rise_collapse_1933_1945")
        self.assertEqual(ch["name"], "ADOLF HITLER")
        self.assertEqual(len(ch["timeline_beats"]), 5)
        self.assertEqual(len(ch["stats_dossier"]), 3)

    def test_catalog_has_50_unique_valid_characters(self):
        self.assertEqual(len(CURATED_CHARACTERS), 50)
        ids = [ch["id"] for ch in CURATED_CHARACTERS]
        self.assertEqual(len(set(ids)), 50)
        for ch in CURATED_CHARACTERS:
            with self.subTest(char=ch["id"]):
                self.assertEqual(len(ch["timeline_beats"]), 5)
                self.assertEqual(len(ch["stats_dossier"]), 3)
                self.assertTrue(ch.get("wikipedia_title"))
                self.assertTrue(ch.get("portrait_query"))
                self.assertEqual(len(ch.get("wikimedia_queries", [])), 5)

    def test_script_word_count_and_clean_format(self):
        for ch in CURATED_CHARACTERS:
            with self.subTest(char=ch["id"]):
                script = generate_character_65s_script(ch)
                words = script.split()
                self.assertGreaterEqual(len(words), 145)
                self.assertNotIn("[", script)
                self.assertNotIn("**", script)

    def test_caption_respects_buffer_5_hashtag_cap(self):
        for ch in CURATED_CHARACTERS:
            cap = build_character_tiktok_caption(ch)
            tags = [tok for tok in cap.split() if tok.startswith("#")]
            self.assertGreaterEqual(len(tags), 3)
            self.assertLessEqual(len(tags), 5)


class CharacterRendererTests(unittest.TestCase):
    def test_cover_and_short_mp4_render_cleanly_at_1080x1920(self):
        ch = pick_next_character(force_id="hitler_rise_collapse_1933_1945")
        with tempfile.TemporaryDirectory() as tmp:
            cover_jpg = os.path.join(tmp, "cover.jpg")
            render_character_cover_9x16(ch, cover_jpg, cache_dir=os.path.join(tmp, "cache"))
            self.assertTrue(os.path.isfile(cover_jpg))
            im = Image.open(cover_jpg)
            self.assertEqual(im.size, (1080, 1920))

            # Build quick 3.5s synthetic narration WAV + Noir SFX to verify full MP4 pipeline
            sr = 44100
            dur = 3.5
            n = int(dur * sr)
            voice_wav = os.path.join(tmp, "voice.wav")
            t = np.linspace(0, dur, n, dtype=np.float32)
            pcm = (0.15 * np.sin(2 * np.pi * 220 * t) * 32767).astype(np.int16)
            with wave.open(voice_wav, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(pcm.tobytes())

            sfx_wav = os.path.join(tmp, "sfx.wav")
            mixed_m4a = os.path.join(tmp, "mixed.m4a")
            synthesize_noir_documentary_soundscape(dur, [0.8, 1.6, 2.4], 2.9, sfx_wav)
            mix_supernova_voice_and_sfx(voice_wav, sfx_wav, mixed_m4a, dur)

            words = [
                {"word": "IN", "start": 0.65, "end": 0.90},
                {"word": "1933", "start": 0.91, "end": 1.30},
                {"word": "PROPAGANDA", "start": 1.31, "end": 1.90},
                {"word": "CHANGED", "start": 1.91, "end": 2.40},
                {"word": "EUROPE", "start": 2.41, "end": 3.10},
            ]
            out_mp4 = os.path.join(tmp, "test_char.mp4")
            render_character_9x16(ch, words, mixed_m4a, dur, out_mp4, fps=15, cache_dir=os.path.join(tmp, "cache"))
            self.assertTrue(os.path.isfile(out_mp4))
            self.assertGreater(os.path.getsize(out_mp4), 50_000)

            cap = cv2.VideoCapture(out_mp4)
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            cap.release()
            self.assertEqual((w, h), (1080, 1920))
            self.assertGreaterEqual(get_audio_duration(out_mp4), 3.0)


class SocialWorkflowSeparationTests(unittest.TestCase):
    def test_social_autopilot_separates_tiktok_characters_from_fb_maps(self):
        with open(".github/workflows/social_autopilot.yml", "r", encoding="utf-8") as fh:
            yml = fh.read()
        self.assertIn("tiktok-historical-character:", yml)
        self.assertIn("facebook-lms-reel:", yml)
        self.assertIn("run_daily_v22.py --mode tiktok", yml)
        self.assertIn("run_daily_v22.py --mode short", yml)
        self.assertIn("TIKTOK_ENDLESS_RANDOM_MODE: '1'", yml)
        self.assertIn("TIKTOK_WARMUP_APPROVAL_TOKEN:", yml)
        self.assertIn("tt_dmin, tt_dmax = 6, 56", yml)
        self.assertIn("default: '20'", yml)
        self.assertNotIn("SOCIAL_CROSSPOST_FACEBOOK: '1'", yml)

    def test_obsolete_map_shorts_workflows_removed(self):
        removed = [
            "short_autopilot.yml",
            "workflows_copy/short_autopilot.yml",
            ".github/workflows/short_autopilot.yml",
            ".github/workflows/fix_missing_shorts_covers.yml",
            "fix_missing_shorts_covers.py",
            ".github/workflows/tiktok_autopilot.yml",
        ]
        for p in removed:
            self.assertFalse(os.path.exists(p), f"Obsolete map-shorts file still exists: {p}")
        with open("run_daily_v22.py", "r", encoding="utf-8") as fh:
            rd = fh.read()
        self.assertNotIn("def run_tiktok_65s(", rd)
        self.assertNotIn("lms_tiktok", rd)

    def test_compute_synced_beat_schedule_is_strictly_increasing(self):
        ch = pick_next_character(force_id="napoleon_rise_waterloo_1799_1815")
        script = generate_character_65s_script(ch)
        toks = script.split()
        words = [{"word": w, "start": 0.1 + i * 0.40, "end": 0.1 + i * 0.40 + 0.35} for i, w in enumerate(toks)]
        dur = 0.1 + len(toks) * 0.40 + 1.8
        starts, t_v = compute_synced_beat_schedule(ch, words, 0.0, dur)
        self.assertEqual(len(starts), 5)
        self.assertEqual(starts[0], 0.0)
        for i in range(4):
            self.assertLess(starts[i], starts[i + 1])
        self.assertLess(starts[-1], t_v)
        self.assertLess(t_v, dur)


if __name__ == "__main__":
    unittest.main()
