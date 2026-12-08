import json
import os
import tempfile
import unittest
from unittest import mock
import wave

import cv2
import numpy as np
from PIL import Image

from character_catalog_v24 import (
    CURATED_CHARACTERS,
    RESERVE_HISTORICAL_SEED_POOL,
    _synthesize_infinite_character,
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
            ok0, fr0 = cap.read()
            cap.set(cv2.CAP_PROP_POS_FRAMES, 5)  # 0.33s @ 15fps — still inside 0.50s cover hold
            ok5, fr5 = cap.read()
            cap.set(cv2.CAP_PROP_POS_FRAMES, 10)  # 0.67s @ 15fps — inside Beat 0
            ok10, fr10 = cap.read()
            cap.release()
            self.assertEqual((w, h), (1080, 1920))
            self.assertTrue(ok0 and ok5 and ok10)
            self.assertLess(float(np.mean(np.abs(fr0.astype(np.float32) - fr5.astype(np.float32)))), 12.0)
            self.assertGreater(float(np.mean(np.abs(fr0.astype(np.float32) - fr10.astype(np.float32)))), 12.0)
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
        self.assertIn("tt_smin, tt_smax = 30, 600", yml)
        self.assertIn("randint(30, 600)", yml)
        self.assertIn("default: '20'", yml)
        self.assertIn("fb_slot:", yml)
        self.assertIn("group: lms-social-${{ inputs.target || 'default' }}", yml)
        self.assertNotIn("SOCIAL_CROSSPOST_FACEBOOK: '1'", yml)

    def test_cronjob_org_sync_includes_tiktok_and_facebook_reels_triggers(self):
        import sync_cronjob_org_tiktok as sc
        lms_jobs = [j for j in sc.JOBS if j["repo"] == "last-map-standing-v22"]
        tt_jobs = [j for j in lms_jobs if j["inputs"].get("target") == "tiktok_only"]
        fb_jobs = [j for j in lms_jobs if j["inputs"].get("target") == "facebook_only"]
        self.assertEqual(len(tt_jobs), 5)
        self.assertEqual(len(fb_jobs), 5)
        self.assertEqual({(j["hour"], j["minute"]) for j in tt_jobs}, {(0, 15), (4, 55), (9, 35), (14, 15), (18, 55)})
        self.assertEqual({(j["hour"], j["minute"]) for j in fb_jobs}, {(0, 37), (5, 17), (9, 57), (14, 37), (19, 17)})
        self.assertEqual({j["inputs"].get("fb_slot") for j in fb_jobs}, {"fb-1", "fb-2", "fb-3", "fb-4", "fb-5"})

    def test_no_github_actions_workflow_uses_schedule_triggers(self):
        import glob
        for wf in sorted(glob.glob(".github/workflows/*.yml")):
            with open(wf, "r", encoding="utf-8") as fh:
                content = fh.read()
            self.assertNotIn("\n  schedule:", content, f"Remove GitHub schedule from {wf}; use cron-job.org API cron only")

    def test_tiktok_4_to_5h_min_gap_guard_pushes_clustered_posts(self):
        import datetime as dt
        from run_daily_v22 import _enforce_tiktok_min_gap_minutes

        now = dt.datetime(2026, 12, 2, 10, 0, tzinfo=dt.timezone.utc)
        with tempfile.TemporaryDirectory() as td:
            hp = os.path.join(td, "published_history.json")
            with open(hp, "w", encoding="utf-8") as fh:
                json.dump(
                    {
                        "tiktok_warmup": [
                            {
                                "date": "2026-12-02",
                                "utc": "09:10:00",
                                "due_at": "2026-12-02T09:15:00Z",
                                "post_id": "abc",
                                "scenario_id": "test",
                            }
                        ]
                    },
                    fh,
                )
            pushed = _enforce_tiktok_min_gap_minutes(15, hist_path=hp, now_utc=now, min_gap_minutes=245, max_gap_minutes=290)
            self.assertGreaterEqual(pushed, 200)
            self.assertLessEqual(pushed, 246)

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


class InfiniteDiscoveryTests(unittest.TestCase):
    def test_reserve_seed_pool_has_no_overlap_with_50_curated_characters(self):
        curated_names = {ch["name"].strip().lower() for ch in CURATED_CHARACTERS}
        self.assertGreaterEqual(len(RESERVE_HISTORICAL_SEED_POOL), 40)
        reserve_names = [row[0].strip().lower() for row in RESERVE_HISTORICAL_SEED_POOL]
        self.assertEqual(len(set(reserve_names)), len(reserve_names))
        self.assertEqual(curated_names & set(reserve_names), set())

    def test_ai_discovery_parses_json_and_blocks_duplicates(self):
        fake_payload = {
            "name": "Ibn Battuta",
            "era_span": "1304 — 1369",
            "location_tag": "TANGIER -> DELHI -> MALI",
            "title_short": "The Moroccan Scholar Who Out-Traveled Marco Polo by 40,000 Miles",
            "subtitle": "THE GREATEST JOURNEY OF THE MEDIEVAL WORLD",
            "category_tag": "EXPLORATION DOSSIER",
            "wikipedia_title": "Ibn_Battuta",
            "portrait_query": "Ibn Battuta manuscript painting",
            "wikimedia_queries": [
                "Ibn Battuta manuscript",
                "Tangier medieval fortress",
                "Delhi Sultanate historical architecture",
                "Timbuktu medieval mosque Mali",
                "Medieval Islamic astrolabe map",
            ],
            "stats_dossier": [
                {"label": "DISTANCE", "value": "117,000 KM"},
                {"label": "YEARS", "value": "29 YRS"},
                {"label": "COUNTRIES", "value": "40+"},
            ],
            "timeline_beats": [
                {"year": 1325, "phase": "DEPARTURE", "headline": "LEAVES TANGIER ALONE AT TWENTY-ONE", "metric": "MILES TRAVELED", "pct": 12},
                {"year": 1332, "phase": "INDIA", "headline": "APPOINTED JUDGE IN THE DELHI SULTANATE", "metric": "INFLUENCE", "pct": 64},
                {"year": 1345, "phase": "CHINA", "headline": "SURVIVES SHIPWRECKS TO REACH QUANZHOU", "metric": "DISTANCE", "pct": 92},
                {"year": 1352, "phase": "SAHARA", "headline": "CROSSES THE DESERT TO THE MALI EMPIRE", "metric": "ENDURANCE", "pct": 85},
                {"year": 1355, "phase": "RIHLA", "headline": "DICTATES THE GREATEST MEDIEVAL TRAVELOGUE", "metric": "LEGACY", "pct": 98},
            ],
            "hook_fact": "In 1325, a twenty-one-year-old law student rode out of Tangier and did not come home for twenty-nine years.",
            "rise_mechanics": "Traveling across caravan routes and royal courts, Ibn Battuta leveraged Islamic legal scholarship to earn patronage from Cairo to Delhi.",
            "turning_point": "Appointed chief judge in India by Muhammad bin Tughluq, he survived erratic court politics and deadly shipwrecks across the Indian Ocean.",
            "fatal_blunder": "Risking one final crossing into the Sahara and the Black Death nearly cost his life and erased all his field notes.",
            "collapse_verdict": "Back in Fez, he dictated the Rihla, preserving an unmatched fourteenth-century portrait of Africa, Asia, and Eurasia.",
            "cta_question": "Why is Ibn Battuta less famous than Marco Polo despite traveling three times farther?",
        }
        published = {f"tiktok:{ch['id']}" for ch in CURATED_CHARACTERS}
        with mock.patch("character_catalog_v24._llm_generate", return_value=json.dumps(fake_payload)), \
             mock.patch("character_catalog_v24._verify_wikipedia_figure", return_value=("Ibn_Battuta", True)):
            ch = _synthesize_infinite_character(published)
        self.assertEqual(ch["name"], "IBN BATTUTA")
        self.assertEqual(len(ch["timeline_beats"]), 5)
        self.assertEqual(len(ch["stats_dossier"]), 3)
        self.assertEqual(len(ch["wikimedia_queries"]), 5)
        self.assertGreaterEqual(len(generate_character_65s_script(ch).split()), 145)

    def test_reserve_fallback_advances_without_repeating_when_offline(self):
        published = {f"tiktok:{ch['id']}" for ch in CURATED_CHARACTERS}
        with mock.patch("character_catalog_v24._llm_generate", return_value=None):
            first = _synthesize_infinite_character(published)
            published.add(f"tiktok:{first['id']}")
            second = _synthesize_infinite_character(published)
        self.assertNotEqual(first["id"], second["id"])
        self.assertNotEqual(first["name"], second["name"])
        self.assertGreaterEqual(len(generate_character_65s_script(second).split()), 145)


class VoiceAndTemplateDiversityTests(unittest.TestCase):
    def test_20_unique_voices_and_20_unique_montage_templates(self):
        from character_renderer_v24 import MONTAGE_TEMPLATES_20, select_montage_template
        from run_daily_v22 import load_config, pick_episode_voice

        cfg = load_config()
        roster = cfg["voice_roster"]
        self.assertEqual(len(roster), 20)
        self.assertEqual(len(set(roster)), 20)
        self.assertEqual(len(MONTAGE_TEMPLATES_20), 20)
        self.assertEqual(len({t["id"] for t in MONTAGE_TEMPLATES_20}), 20)

        with tempfile.TemporaryDirectory() as td:
            hp = os.path.join(td, "published_history.json")
            used_voices = []
            used_tpls = []
            for _ in range(10):
                with open(hp, "w", encoding="utf-8") as fh:
                    json.dump({"recent_voices": used_voices, "recent_templates": used_tpls}, fh)
                v, _ = pick_episode_voice(cfg, {"id": "same_seed_test"}, hist_path=hp)
                tpl = select_montage_template("same_seed_test", recent_templates=used_tpls)
                self.assertNotIn(v, used_voices)
                self.assertNotIn(tpl["id"], used_tpls)
                used_voices.append(v)
                used_tpls.append(tpl["id"])

    def test_distinct_montage_templates_render_1080x1920_cleanly(self):
        from character_renderer_v24 import MONTAGE_TEMPLATES_20
        ch = pick_next_character(force_id="cleopatra_vii_alexandria_51bce_30bce")
        with tempfile.TemporaryDirectory() as td:
            wav_path = os.path.join(td, "sfx.wav")
            m4a_path = os.path.join(td, "mix.m4a")
            synthesize_noir_documentary_soundscape(3.2, [1.2, 2.0], 2.5, wav_path)
            mix_supernova_voice_and_sfx(wav_path, wav_path, m4a_path, 3.2)
            words = [{"word": "CLEOPATRA", "start": 0.2, "end": 0.6}, {"word": "RULED", "start": 0.7, "end": 1.1}]
            for tidx in (2, 14):
                out_mp4 = os.path.join(td, f"tpl_{tidx}.mp4")
                render_character_9x16(
                    ch, words, m4a_path, 3.2, out_mp4, fps=12, cache_dir=td, montage_template=MONTAGE_TEMPLATES_20[tidx]
                )
                cap = cv2.VideoCapture(out_mp4)
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                cap.release()
                self.assertEqual((w, h), (1080, 1920))

    def test_run_tiktok_character_65s_dry_run_qa_passes_end_to_end(self):
        from run_daily_v22 import load_config, run_tiktok_character_65s
        cfg = load_config()
        ch = pick_next_character(force_id="winston_churchill_finest_hour_1940_1945")
        with tempfile.TemporaryDirectory() as td:
            sr = 44100
            dur = 3.2
            t = np.linspace(0, dur, int(dur * sr), dtype=np.float32)
            pcm = (0.12 * np.sin(2 * np.pi * 220 * t) * 32767).astype(np.int16)
            voice_wav = os.path.join(td, "v.wav")
            with wave.open(voice_wav, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(pcm.tobytes())
            out_mp4, pub_id = run_tiktok_character_65s(
                cfg, ch, td, dry_run=True, demo_fast=True, voice_audio=voice_wav
            )
            self.assertIsNone(pub_id)
            self.assertTrue(os.path.isfile(out_mp4))


class FacebookWeekly30StoryCommentTests(unittest.TestCase):
    def test_facebook_weekly_30_cap_and_story_plus_comment(self):
        import datetime as dt
        import facebook_v22 as fb
        import run_daily_v22 as rd

        now = dt.datetime.now(dt.timezone.utc)
        today_str = now.strftime("%Y-%m-%d")
        with tempfile.TemporaryDirectory() as td:
            hp = os.path.join(td, "published_history.json")
            rows = [
                {"date": today_str, "utc": "00:10", "slot": f"s-{i}", "video_id": str(i), "scenario_id": f"sc-{i}"}
                for i in range(30)
            ]
            with open(hp, "w", encoding="utf-8") as fh:
                json.dump({"facebook_reels_warmup": rows}, fh)

            with mock.patch.object(rd, "BASE_DIR", td), mock.patch.dict(
                os.environ,
                {
                    "FB_WARMUP_SLOT": "fb-1",
                    "FB_WARMUP_DAILY_CAP": "50",
                    "FB_WARMUP_WEEKLY_CAP": "30",
                    "FB_ENDLESS_4_5H_MODE": "0",
                },
            ):
                self.assertFalse(rd._facebook_reels_warmup_slot_available(dry_run=False))

        # Test first comment builder + comment poster + Story fallback
        sim = {
            "scenario": {"id": "ww_test", "title_short": "WHO SURVIVES ZERO OIL?", "arena": "world"},
            "winner": {"name": "Norway"},
            "runner_up": {"name": "Brazil"},
            "first_out": [{"name": "Singapore"}],
        }
        cmt = fb.build_fb_reel_first_comment(sim)
        self.assertIn("WHO SURVIVES ZERO OIL?", cmt)
        self.assertIn("Norway", cmt)

        with mock.patch.dict(
            os.environ,
            {
                "FB_PAGE_ID": "12345",
                "FB_PAGE_ACCESS_TOKEN": "tok",
                "SUPERNOVA_ALLOW_PUBLISH": "1",
            },
        ):
            with mock.patch("facebook_v22.assert_publish_unlocked", return_value=None), mock.patch(
                "facebook_v22.create_story_teaser_clip", return_value="/tmp/story.mp4"
            ), mock.patch("facebook_v22.upload_fb_video_story", side_effect=RuntimeError("video_stories disabled")), mock.patch(
                "facebook_v22.upload_fb_photo_story", return_value="photo_story_99"
            ):
                with tempfile.NamedTemporaryFile(suffix=".jpg") as tf:
                    res = fb.upload_fb_story_for_publication("/tmp/reel.mp4", thumb_path=tf.name)
                    self.assertEqual(res, {"story_id": "photo_story_99", "story_type": "photo_story"})

            class _FakeResp:
                status_code = 200
                text = '{"id": "cmt_777"}'
                def json(self):
                    return {"id": "cmt_777"}

            with mock.patch("facebook_v22.assert_publish_unlocked", return_value=None), mock.patch(
                "time.sleep", return_value=None
            ), mock.patch("requests.post", return_value=_FakeResp()) as mpost:
                cid = fb.post_fb_comment("vid_111", cmt)
                self.assertEqual(cid, "cmt_777")
                self.assertIn("/vid_111/comments", mpost.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
