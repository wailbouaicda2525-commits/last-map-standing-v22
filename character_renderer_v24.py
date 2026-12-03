"""
character_renderer_v24.py — Behance-Inspired Swiss Editorial / Dark Brutalist Noir 9:16 Montage Engine.

Visual Grammar:
  - Deep Obsidian Charcoal (#08090C), Archival Bone Ivory (#EAE4D7), Swiss Vermilion (#E12D27), Imperial Gold (#DFB456)
  - Silver-gelatin monochrome archival grading with subtle 35mm film grain & corner registration crosshairs
  - 5-beat kinetic layout choreography (Split Brutalist Frame, Layered Data Collage, Cinemascope 2.39:1 Strip,
    Asymmetric Fracture, and Verdict Dossier + Follow CTA)
  - Frame 0 === bespoke 1080x1920 Behance Poster Miniature (thumbnailOffset=0)
  - Word-by-word synced kinetic subtitles in TikTok mobile safe zone
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Tuple

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from map_geometry_v22 import FONT_ANTON, FONT_BLACK, FONT_BOLD, FONT_MONO, get_font

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

OBSIDIAN = (8, 9, 12)
PANEL_DARK = (15, 17, 23)
IVORY = (238, 233, 222)
MUTED_IVORY = (162, 158, 148)
GRID_LINE = (34, 38, 48)

_BLOCKED_IMAGE_TOKENS = (
    "swastika", "nazi_flag", "flag_of_germany_1935", "reichsadler",
    "hakenkreuz", "ss_rune", "totenkopf", "coat_of_arms", "emblem",
    "icon", "logo", "locator", "blank_map", ".svg", ".pdf",
)


def _ease_out(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 1.0 - (1.0 - x) ** 3


def _ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return x * x * (3.0 - 2.0 * x)


def _fit_font(draw: ImageDraw.ImageDraw, text: str, font_path: str, max_w: int, max_sz: int, min_sz: int = 24):
    for sz in range(max_sz, min_sz - 1, -2):
        f = get_font(font_path, sz)
        if draw.textlength(text, font=f) <= max_w:
            return f
    return get_font(font_path, min_sz)


def _wrap_lines(draw: ImageDraw.ImageDraw, text: str, font, max_w: int, max_lines: int = 3) -> List[str]:
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if draw.textlength(cand, font=font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
            if len(lines) >= max_lines - 1:
                break
    if cur:
        rem_idx = sum(len(l.split()) for l in lines)
        leftover = " ".join(words[rem_idx:])
        lines.append(leftover if leftover else cur)
    return lines[:max_lines]


# 20 Distinct Behance-Grade Swiss Editorial / Dark Brutalist Noir Montage Templates
_LAYOUT_ARCHETYPES = (
    "split_rail",
    "offset_card",
    "cinemascope",
    "dual_fracture",
    "tall_portrait",
    "museum_passepartout",
    "brutalist_banner",
)

MONTAGE_TEMPLATES_20: List[Dict[str, Any]] = [
    {"id": "T01_SWISS_VERMILION",     "accent_rgb": (225, 45, 39),   "sec_rgb": (223, 180, 86),  "bg_tint_rgb": (10, 11, 15), "beat_order": ["split_rail", "offset_card", "cinemascope", "dual_fracture", "tall_portrait"],          "caption_style": "dark_pill",       "timeline_style": "nodes",          "texture_mode": "grain_35mm",      "kb_direction":  1, "transition_fx": "shutter_flash"},
    {"id": "T02_IMPERIAL_GOLD",       "accent_rgb": (223, 180, 86),  "sec_rgb": (238, 233, 222), "bg_tint_rgb": (14, 12, 9),  "beat_order": ["museum_passepartout", "cinemascope", "offset_card", "tall_portrait", "dual_fracture"], "caption_style": "editorial_bar",   "timeline_style": "tick_ruler",     "texture_mode": "vignette_grain",  "kb_direction": -1, "transition_fx": "iris_dim"},
    {"id": "T03_COBALT_BLUEPRINT",    "accent_rgb": (68, 138, 255),  "sec_rgb": (212, 224, 244), "bg_tint_rgb": (7, 11, 20),  "beat_order": ["cinemascope", "split_rail", "brutalist_banner", "offset_card", "museum_passepartout"], "caption_style": "solid_highlight", "timeline_style": "segmented_bars", "texture_mode": "scanlines",       "kb_direction":  1, "transition_fx": "accent_wipe"},
    {"id": "T04_COPPER_ARCHIVAL",     "accent_rgb": (214, 112, 54),  "sec_rgb": (236, 212, 168), "bg_tint_rgb": (16, 10, 8),  "beat_order": ["tall_portrait", "dual_fracture", "museum_passepartout", "cinemascope", "offset_card"], "caption_style": "brutalist_box",   "timeline_style": "step_pills",     "texture_mode": "grain_35mm",      "kb_direction": -1, "transition_fx": "hard_cut"},
    {"id": "T05_BORDEAUX_BLOOD",      "accent_rgb": (184, 38, 62),   "sec_rgb": (232, 218, 206), "bg_tint_rgb": (16, 8, 11),  "beat_order": ["brutalist_banner", "tall_portrait", "dual_fracture", "split_rail", "cinemascope"],     "caption_style": "solid_highlight", "timeline_style": "nodes",          "texture_mode": "vignette_grain",  "kb_direction":  1, "transition_fx": "shutter_flash"},
    {"id": "T06_EMERALD_DOSSIER",     "accent_rgb": (46, 178, 128),  "sec_rgb": (222, 232, 218), "bg_tint_rgb": (7, 15, 12),  "beat_order": ["offset_card", "museum_passepartout", "split_rail", "brutalist_banner", "tall_portrait"], "caption_style": "dark_pill",       "timeline_style": "tick_ruler",     "texture_mode": "clean_gallery",   "kb_direction": -1, "transition_fx": "accent_wipe"},
    {"id": "T07_SILVER_GELATIN",      "accent_rgb": (214, 220, 230), "sec_rgb": (180, 190, 205), "bg_tint_rgb": (11, 12, 15), "beat_order": ["museum_passepartout", "tall_portrait", "cinemascope", "split_rail", "brutalist_banner"], "caption_style": "editorial_bar",   "timeline_style": "segmented_bars", "texture_mode": "grain_35mm",      "kb_direction":  1, "transition_fx": "iris_dim"},
    {"id": "T08_AMBER_MICROFILM",     "accent_rgb": (235, 152, 48),  "sec_rgb": (244, 232, 204), "bg_tint_rgb": (15, 12, 7),  "beat_order": ["dual_fracture", "cinemascope", "offset_card", "museum_passepartout", "split_rail"],    "caption_style": "brutalist_box",   "timeline_style": "step_pills",     "texture_mode": "scanlines",       "kb_direction": -1, "transition_fx": "shutter_flash"},
    {"id": "T09_PRUSSIAN_STEEL",      "accent_rgb": (78, 168, 212),  "sec_rgb": (228, 194, 114), "bg_tint_rgb": (8, 13, 18),  "beat_order": ["split_rail", "brutalist_banner", "tall_portrait", "cinemascope", "dual_fracture"],     "caption_style": "dark_pill",       "timeline_style": "tick_ruler",     "texture_mode": "vignette_grain",  "kb_direction":  1, "transition_fx": "hard_cut"},
    {"id": "T10_OCHRE_CHRONICLE",     "accent_rgb": (208, 164, 72),  "sec_rgb": (225, 68, 52),   "bg_tint_rgb": (14, 13, 9),  "beat_order": ["offset_card", "split_rail", "dual_fracture", "tall_portrait", "museum_passepartout"],    "caption_style": "solid_highlight", "timeline_style": "nodes",          "texture_mode": "grain_35mm",      "kb_direction": -1, "transition_fx": "accent_wipe"},
    {"id": "T11_VENETIAN_CRIMSON",    "accent_rgb": (212, 58, 46),   "sec_rgb": (242, 224, 196), "bg_tint_rgb": (15, 9, 9),   "beat_order": ["cinemascope", "offset_card", "museum_passepartout", "dual_fracture", "brutalist_banner"], "caption_style": "editorial_bar",  "timeline_style": "step_pills",     "texture_mode": "vignette_grain",  "kb_direction":  1, "transition_fx": "iris_dim"},
    {"id": "T12_TITANIUM_CYAN",       "accent_rgb": (56, 202, 218),  "sec_rgb": (236, 240, 245), "bg_tint_rgb": (7, 13, 16),  "beat_order": ["brutalist_banner", "dual_fracture", "cinemascope", "offset_card", "split_rail"],       "caption_style": "brutalist_box",   "timeline_style": "segmented_bars", "texture_mode": "scanlines",       "kb_direction": -1, "transition_fx": "shutter_flash"},
    {"id": "T13_BRONZE_PARCHMENT",    "accent_rgb": (196, 146, 86),  "sec_rgb": (236, 228, 214), "bg_tint_rgb": (15, 12, 10), "beat_order": ["tall_portrait", "museum_passepartout", "offset_card", "split_rail", "cinemascope"],    "caption_style": "dark_pill",       "timeline_style": "tick_ruler",     "texture_mode": "grain_35mm",      "kb_direction":  1, "transition_fx": "hard_cut"},
    {"id": "T14_OXBLOOD_NOIR",        "accent_rgb": (204, 48, 86),   "sec_rgb": (224, 186, 102), "bg_tint_rgb": (14, 8, 11),  "beat_order": ["dual_fracture", "split_rail", "brutalist_banner", "tall_portrait", "offset_card"],     "caption_style": "solid_highlight", "timeline_style": "nodes",          "texture_mode": "vignette_grain",  "kb_direction": -1, "transition_fx": "accent_wipe"},
    {"id": "T15_OBSIDIAN_JADE",       "accent_rgb": (72, 192, 152),  "sec_rgb": (234, 212, 148), "bg_tint_rgb": (8, 14, 13),  "beat_order": ["museum_passepartout", "offset_card", "tall_portrait", "cinemascope", "split_rail"],    "caption_style": "editorial_bar",   "timeline_style": "step_pills",     "texture_mode": "clean_gallery",   "kb_direction":  1, "transition_fx": "iris_dim"},
    {"id": "T16_BURNT_SIENNA",        "accent_rgb": (224, 96, 52),   "sec_rgb": (238, 224, 198), "bg_tint_rgb": (16, 10, 7),  "beat_order": ["split_rail", "cinemascope", "dual_fracture", "brutalist_banner", "museum_passepartout"], "caption_style": "brutalist_box",   "timeline_style": "segmented_bars", "texture_mode": "grain_35mm",      "kb_direction": -1, "transition_fx": "shutter_flash"},
    {"id": "T17_GUNMETAL_VIOLET",     "accent_rgb": (158, 118, 238), "sec_rgb": (232, 228, 244), "bg_tint_rgb": (11, 10, 18), "beat_order": ["offset_card", "brutalist_banner", "cinemascope", "split_rail", "tall_portrait"],       "caption_style": "dark_pill",       "timeline_style": "tick_ruler",     "texture_mode": "scanlines",       "kb_direction":  1, "transition_fx": "accent_wipe"},
    {"id": "T18_SAFFRON_INK",         "accent_rgb": (244, 184, 52),  "sec_rgb": (228, 62, 54),   "bg_tint_rgb": (12, 12, 10), "beat_order": ["cinemascope", "tall_portrait", "split_rail", "museum_passepartout", "dual_fracture"],  "caption_style": "solid_highlight", "timeline_style": "nodes",          "texture_mode": "vignette_grain",  "kb_direction": -1, "transition_fx": "hard_cut"},
    {"id": "T19_CHALK_CHARCOAL",      "accent_rgb": (236, 232, 222), "sec_rgb": (225, 65, 55),   "bg_tint_rgb": (12, 12, 14), "beat_order": ["tall_portrait", "offset_card", "brutalist_banner", "dual_fracture", "cinemascope"],    "caption_style": "editorial_bar",   "timeline_style": "step_pills",     "texture_mode": "clean_gallery",   "kb_direction":  1, "transition_fx": "iris_dim"},
    {"id": "T20_PLATINUM_OBSIDIAN",   "accent_rgb": (126, 178, 248), "sec_rgb": (226, 188, 92),  "bg_tint_rgb": (8, 9, 14),   "beat_order": ["brutalist_banner", "museum_passepartout", "offset_card", "cinemascope", "tall_portrait"], "caption_style": "brutalist_box", "timeline_style": "segmented_bars", "texture_mode": "grain_35mm",      "kb_direction": -1, "transition_fx": "shutter_flash"},
]


def select_montage_template(
    char_id: str,
    recent_templates: List[str] | None = None,
    forced_id: str | None = None,
) -> Dict[str, Any]:
    """Pick one of the 20 distinct montage templates while avoiding recent repeats."""
    if forced_id:
        for tpl in MONTAGE_TEMPLATES_20:
            if tpl["id"] == forced_id:
                return tpl
    recent_set = set((recent_templates or [])[-12:])
    h = int(hashlib.sha256(str(char_id).encode("utf-8")).hexdigest()[:8], 16)
    start_idx = h % len(MONTAGE_TEMPLATES_20)
    for offset in range(len(MONTAGE_TEMPLATES_20)):
        cand = MONTAGE_TEMPLATES_20[(start_idx + offset) % len(MONTAGE_TEMPLATES_20)]
        if cand["id"] not in recent_set:
            return cand
    return MONTAGE_TEMPLATES_20[start_idx]


def _grade_archival_noir(img_rgb: Image.Image, accent_rgb: Tuple[int, int, int], contrast: float = 1.28) -> Image.Image:
    """Apply Behance silver-gelatin monochrome noir grading with deep shadows & subtle warm highlight tint."""
    gray = ImageOps.grayscale(img_rgb)
    gray = ImageOps.autocontrast(gray, cutoff=2)
    # Apply subtle silver-gelatin warm split-tone LUT
    arr = np.array(gray, dtype=np.float32) / 255.0
    # S-curve cinematic contrast
    arr = np.clip((arr - 0.5) * contrast + 0.5, 0.0, 1.0)
    arr = arr ** 1.08

    r = np.clip(arr * 242.0 + (1.0 - arr) * 9.0, 0, 255)
    g = np.clip(arr * 236.0 + (1.0 - arr) * 10.0, 0, 255)
    b = np.clip(arr * 224.0 + (1.0 - arr) * 14.0, 0, 255)
    graded = np.stack([r, g, b], axis=-1).astype(np.uint8)
    out = Image.fromarray(graded, mode="RGB")
    return out


def _procedural_swiss_noir_plate(char: Dict[str, Any], beat_idx: int, w: int = 1080, h: int = 1440) -> Image.Image:
    """
    Generate an editorial Behance-grade procedural archival plate (offline-proof fallback).
    Each beat_idx produces a distinct Brutalist/Swiss architectural composition — never blank!
    """
    accent = tuple(char.get("accent_rgb", (225, 45, 39)))
    sec = tuple(char.get("secondary_rgb", (223, 180, 86)))
    beats = char.get("timeline_beats") or []
    beat = beats[beat_idx % len(beats)] if beats else {"year": 1900, "phase": "ARCHIVE", "pct": 50}
    mono = char.get("monogram", "HX")

    img = Image.new("RGB", (w, h), (11, 13, 18))
    d = ImageDraw.Draw(img, "RGBA")

    # 1) Atmospheric radial chiaroscuro spotlight
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = w * (0.50 if beat_idx % 2 == 0 else 0.42 + 0.16 * (beat_idx % 3))
    cy = h * (0.42 if beat_idx != 4 else 0.56)
    dist = np.sqrt(((xx - cx) / (w * 0.58)) ** 2 + ((yy - cy) / (h * 0.48)) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.8
    base_arr = np.zeros((h, w, 3), dtype=np.float32)
    base_arr[:, :, 0] = 10 + glow * 54
    base_arr[:, :, 1] = 12 + glow * 52
    base_arr[:, :, 2] = 16 + glow * 58
    if beat_idx in (0, 3, 4):
        rim = np.clip(1.0 - np.abs(dist - 0.52) * 3.5, 0.0, 1.0) ** 2
        base_arr[:, :, 0] += rim * accent[0] * 0.16
        base_arr[:, :, 1] += rim * accent[1] * 0.16
        base_arr[:, :, 2] += rim * accent[2] * 0.16
    img = Image.fromarray(np.clip(base_arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay, "RGBA")

    # 2) Precision Swiss drafting grid
    step = 90
    for gx in range(0, w, step):
        d.line([(gx, 0), (gx, h)], fill=(255, 255, 255, 14), width=1)
    for gy in range(0, h, step):
        d.line([(0, gy), (w, gy)], fill=(255, 255, 255, 14), width=1)

    # 3) Beat-specific brutalist architectural / portrait silhouette geometry
    if beat_idx == 0:
        # Monumental chiaroscuro bust silhouette + subtle ghost monogram watermark
        d.text((w // 2, int(h * 0.43)), mono, font=get_font(FONT_ANTON, 520),
               fill=(238, 233, 222, 22), anchor="mm")
        # Abstract editorial portrait bust silhouette
        d.ellipse((w // 2 - 140, int(h * 0.22), w // 2 + 140, int(h * 0.46)),
                  fill=(22, 25, 32, 235), outline=(238, 233, 222, 60), width=2)
        d.polygon([
            (w // 2 - 280, int(h * 0.84)),
            (w // 2 - 210, int(h * 0.52)),
            (w // 2, int(h * 0.47)),
            (w // 2 + 210, int(h * 0.52)),
            (w // 2 + 280, int(h * 0.84)),
        ], fill=(18, 21, 28, 240), outline=(238, 233, 222, 52))
        d.line([(w // 2, int(h * 0.10)), (w // 2, int(h * 0.90))], fill=(*accent, 95), width=2)
    elif beat_idx == 1:
        # Rise: Ascending brutalist columns + concentric compass arcs
        for ci in range(5):
            col_h = int(h * (0.22 + ci * 0.11))
            x0 = 120 + ci * 175
            d.rectangle((x0, h - col_h - 140, x0 + 115, h - 140),
                        fill=(26, 29, 38, 210), outline=(238, 233, 222, 46), width=2)
        d.arc((160, 180, w - 160, 180 + (w - 320)), 200, 340, fill=(*accent, 140), width=4)
        d.arc((240, 260, w - 240, 260 + (w - 480)), 180, 360, fill=(*sec, 105), width=2)
    elif beat_idx == 2:
        # Peak: Expansive geometric horizon & concentric command rings (no text collision)
        for rad in (140, 250, 370, 500):
            d.ellipse((w // 2 - rad, int(h * 0.48) - rad, w // 2 + rad, int(h * 0.48) + rad),
                      outline=(238, 233, 222, 34 if rad != 250 else 95), width=2)
        d.polygon([(0, int(h * 0.72)), (w, int(h * 0.36)), (w, int(h * 0.42)), (0, int(h * 0.78))],
                  fill=(*accent, 68))
        d.line([(0, int(h * 0.48)), (w, int(h * 0.48))], fill=(*sec, 70), width=2)
        d.line([(w // 2, int(h * 0.14)), (w // 2, int(h * 0.82))], fill=(238, 233, 222, 42), width=1)
    elif beat_idx == 3:
        # Turning point: Sharp diagonal fracture + opposing vector planes
        d.polygon([(0, 0), (int(w * 0.68), 0), (int(w * 0.32), h), (0, h)], fill=(22, 25, 33, 225))
        d.line([(int(w * 0.68), 0), (int(w * 0.32), h)], fill=(*accent, 210), width=5)
        for k in range(6):
            yy_k = int(h * 0.25) + k * 95
            d.rectangle((int(w * 0.15), yy_k, int(w * 0.85), yy_k + 26), fill=(238, 233, 222, 20))
    else:
        # Collapse / Verdict: Diminishing monolith + stark letterbox horizon
        d.rectangle((0, int(h * 0.56), w, h), fill=(7, 8, 11, 245))
        d.line([(80, int(h * 0.56)), (w - 80, int(h * 0.56))], fill=(*accent, 185), width=3)
        for bar_i in range(8):
            bw = int((w - 220) * max(0.08, 1.0 - bar_i * 0.11))
            y_b = int(h * 0.20) + bar_i * 46
            d.rectangle((110, y_b, 110 + bw, y_b + 18), fill=(238, 233, 222, 26 + bar_i * 5))

    img = Image.alpha_composite(img, overlay).convert("RGB")

    # 4) Halftone subtle scanlines for vintage print texture
    arr = np.array(img)
    arr[::4, :, :] = (arr[::4, :, :].astype(np.float32) * 0.90).astype(np.uint8)
    return Image.fromarray(arr)


_USER_AGENT = "BehanceEditorialHistoryBot/1.0 (https://github.com/wailbouaicda2525-commits)"


def _url_is_clean_image(title_or_url: str, mime: str = "", width: int = 999, height: int = 999) -> bool:
    low = str(title_or_url or "").lower()
    if any(tok in low for tok in _BLOCKED_IMAGE_TOKENS):
        return False
    if mime and mime.lower() not in ("image/jpeg", "image/jpg", "image/png", "image/webp"):
        return False
    if width < 360 or height < 260:
        return False
    return True


def _fetch_wikimedia_commons_urls(query: str, limit: int = 10) -> List[str]:
    urls: List[str] = []
    try:
        params = urllib.parse.urlencode({
            "action": "query",
            "generator": "search",
            "gsrsearch": f"{query} filetype:bitmap",
            "gsrnamespace": "6",
            "gsrlimit": str(limit),
            "prop": "imageinfo",
            "iiprop": "url|size|mime",
            "iiurlwidth": "1200",
            "format": "json",
        })
        req = urllib.request.Request(
            f"https://commons.wikimedia.org/w/api.php?{params}",
            headers={"User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = list(((data.get("query") or {}).get("pages") or {}).values())
        for pg in pages:
            title_low = str(pg.get("title") or "")
            infos = pg.get("imageinfo") or []
            if not infos:
                continue
            info = infos[0]
            if not _url_is_clean_image(
                title_low,
                mime=str(info.get("mime") or ""),
                width=int(info.get("width") or 0),
                height=int(info.get("height") or 0),
            ):
                continue
            u = info.get("thumburl") or info.get("url")
            if u:
                urls.append(str(u))
    except Exception:
        pass
    return urls


def _fetch_wikipedia_urls(query: str, wikipedia_title: str | None = None) -> List[str]:
    urls: List[str] = []
    headers = {"User-Agent": _USER_AGENT}
    # 1) Direct Wikipedia article media-list (when wikipedia_title is supplied)
    if wikipedia_title:
        try:
            slug = urllib.parse.quote(str(wikipedia_title).replace(" ", "_"))
            req = urllib.request.Request(
                f"https://en.wikipedia.org/api/rest_v1/page/media-list/{slug}",
                headers=headers,
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("items") or []:
                if item.get("type") != "image":
                    continue
                title = str(item.get("title") or "")
                srcset = item.get("srcset") or []
                cand_url = None
                if srcset:
                    cand_url = srcset[-1].get("src")
                elif item.get("original"):
                    cand_url = item["original"].get("source")
                if not cand_url:
                    continue
                if cand_url.startswith("//"):
                    cand_url = "https:" + cand_url
                if _url_is_clean_image(title + " " + cand_url):
                    urls.append(str(cand_url))
        except Exception:
            pass

    # 2) Wikipedia search pageimages for specific historical event query
    try:
        params = urllib.parse.urlencode({
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": "6",
            "prop": "pageimages",
            "piprop": "thumbnail|original",
            "pithumbsize": "1200",
            "format": "json",
        })
        req = urllib.request.Request(f"https://en.wikipedia.org/w/api.php?{params}", headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = list(((data.get("query") or {}).get("pages") or {}).values())
        for pg in pages:
            thumb = (pg.get("thumbnail") or {})
            orig = (pg.get("original") or {})
            u = thumb.get("source") or orig.get("source")
            w = int(thumb.get("width") or orig.get("width") or 800)
            h = int(thumb.get("height") or orig.get("height") or 600)
            if u and _url_is_clean_image(str(u), width=w, height=h):
                urls.append(str(u))
    except Exception:
        pass
    return urls


def _fetch_openverse_urls(query: str) -> List[str]:
    urls: List[str] = []
    try:
        params = urllib.parse.urlencode({
            "q": query,
            "license_type": "pdm,cc0",
            "page_size": "6",
        })
        req = urllib.request.Request(
            f"https://api.openverse.org/v1/images/?{params}",
            headers={"User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for res in data.get("results") or []:
            u = res.get("url") or res.get("thumbnail")
            w = int(res.get("width") or 600)
            h = int(res.get("height") or 400)
            if u and _url_is_clean_image(str(u), width=w, height=h):
                urls.append(str(u))
    except Exception:
        pass
    return urls


def _download_clean_archival_image(
    queries: List[str],
    seen_urls: set[str],
    accent_rgb: Tuple[int, int, int],
    wikipedia_title: str | None = None,
) -> Image.Image | None:
    """Try Wikimedia Commons -> Wikipedia -> Openverse across candidate queries until a real image loads."""
    headers = {"User-Agent": _USER_AGENT}
    candidate_urls: List[str] = []
    for q in queries:
        if not q:
            continue
        candidate_urls.extend(_fetch_wikimedia_commons_urls(q, limit=8))
    if wikipedia_title or queries:
        candidate_urls.extend(_fetch_wikipedia_urls(queries[0] if queries else "", wikipedia_title=wikipedia_title))
    if queries:
        candidate_urls.extend(_fetch_openverse_urls(queries[0]))

    for url in candidate_urls:
        if url in seen_urls:
            continue
        seen_urls.add(url)
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read()
            pil = Image.open(io.BytesIO(raw)).convert("RGB")
            if pil.width >= 320 and pil.height >= 240:
                return _grade_archival_noir(pil, accent_rgb=accent_rgb)
        except Exception:
            continue
    return None


def _fetch_wikimedia_url_for_query(query: str) -> str | None:
    """Backwards-compatible single-URL helper across Wikimedia Commons & Wikipedia."""
    urls = _fetch_wikimedia_commons_urls(query, limit=6)
    if urls:
        return urls[0]
    wiki = _fetch_wikipedia_urls(query)
    return wiki[0] if wiki else None


_LAST_FETCH_STATS: Dict[str, int] = {"real_count": 0, "total_count": 30, "real_video_count": 0, "total_video_count": 10}


def get_last_archival_fetch_stats() -> Dict[str, int]:
    return dict(_LAST_FETCH_STATS)


def fetch_character_archive_plates(
    char: Dict[str, Any],
    cache_dir: str | None = None,
    include_portrait: bool = False,
    target_count: int = 30,
) -> List[Image.Image]:
    """
    Fetch >=30 beat-synchronized authentic archival photographs for `char` (plus optional Cover portrait).
    Uses Wikimedia Commons -> Wikipedia Media/PageImages -> Openverse Public Domain -> Behance fallback.
    Every plate is graded in silver-gelatin monochrome noir.
    """
    accent = tuple(char.get("accent_rgb", (225, 45, 39)))
    queries = list(char.get("wikimedia_queries") or [])
    beats = list(char.get("timeline_beats") or [])
    wiki_title = char.get("wikipedia_title")
    name = str(char.get("name") or "")
    loc_tag = str(char.get("location_tag") or "")
    target_count = max(5, int(target_count))
    seen_urls: set[str] = set()
    plates: List[Image.Image] = []
    real_count = 0

    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)

    # Fetch dedicated Cover / Verdict archival portrait FIRST (before 30+ plates consume seen_urls)
    portrait_img = None
    portrait_cache = os.path.join(cache_dir, "cover_portrait.jpg") if cache_dir else None
    if portrait_cache and os.path.exists(portrait_cache):
        try:
            portrait_img = Image.open(portrait_cache).convert("RGB")
            real_count += 1
        except Exception:
            portrait_img = None
    if portrait_img is None and include_portrait and (char.get("portrait_query") or wiki_title):
        p_queries = [
            str(char.get("portrait_query") or ""),
            f"{name} portrait",
            f"{name} bust statue painting",
        ]
        portrait_img = _download_clean_archival_image(
            p_queries,
            seen_urls=seen_urls,
            accent_rgb=accent,
            wikipedia_title=wiki_title,
        )
        if portrait_img is not None:
            real_count += 1
            if portrait_cache:
                portrait_img.save(portrait_cache, "JPEG", quality=92)

    if cache_dir:
        for idx in range(target_count + 5):
            cf = os.path.join(cache_dir, f"plate_{idx}.jpg")
            if os.path.exists(cf):
                try:
                    plates.append(Image.open(cf).convert("RGB"))
                    real_count += 1
                except Exception:
                    pass

    if len(plates) < target_count:
        # Collect rich pool of real candidate URLs across Wikipedia gallery, Wikimedia Commons & Openverse
        candidate_urls: List[str] = []
        if wiki_title or queries:
            candidate_urls.extend(_fetch_wikipedia_urls(queries[0] if queries else name, wikipedia_title=wiki_title))
        expanded_queries = list(queries) + [
            f"{name} historical",
            f"{name} archive",
            f"{name} portrait",
            f"{loc_tag} historical" if loc_tag else "",
        ]
        for b in beats:
            expanded_queries.append(f"{name} {b.get('phase', '')} {b.get('year', '')}".strip())
        for q in expanded_queries:
            if not q or len(candidate_urls) >= target_count + 25:
                continue
            for u in _fetch_wikimedia_commons_urls(q, limit=10):
                if u not in candidate_urls:
                    candidate_urls.append(u)
        if queries:
            for u in _fetch_openverse_urls(queries[0]):
                if u not in candidate_urls:
                    candidate_urls.append(u)

        headers = {"User-Agent": _USER_AGENT}
        seen_hashes: set[str] = set()
        for url in candidate_urls:
            if len(plates) >= target_count:
                break
            if url in seen_urls:
                continue
            seen_urls.add(url)
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=9) as resp:
                    raw = resp.read()
                pil = Image.open(io.BytesIO(raw)).convert("RGB")
                if pil.width >= 320 and pil.height >= 240:
                    sig = hashlib.md5(pil.resize((20, 20)).tobytes()).hexdigest()
                    if sig in seen_hashes:
                        continue
                    seen_hashes.add(sig)
                    graded = _grade_archival_noir(pil, accent_rgb=accent)
                    if cache_dir:
                        graded.save(os.path.join(cache_dir, f"plate_{len(plates)}.jpg"), "JPEG", quality=90)
                    plates.append(graded)
                    real_count += 1
            except Exception:
                continue

    while len(plates) < target_count:
        idx = len(plates)
        fb = plates[idx % len(plates)] if plates else _procedural_swiss_noir_plate(char, idx, w=1080, h=1440)
        plates.append(fb)

    _LAST_FETCH_STATS["real_count"] = real_count
    _LAST_FETCH_STATS["total_count"] = len(plates) + (1 if include_portrait else 0)

    if include_portrait:
        return plates + [portrait_img if portrait_img is not None else plates[0]]
    return plates


def fetch_character_video_clips(
    char: Dict[str, Any],
    cache_dir: str | None = None,
    target_count: int = 10,
) -> List[str]:
    """
    Fetch >=10 real public-domain archival video clips (Wikimedia Commons + Internet Archive)
    matching the historical figure, era, and regional setting for high-energy short/long documentaries.
    """
    from forgotten_cities_renderer import (
        _wikimedia_video_search_urls,
        _archive_org_video_urls,
        _trim_and_verify_video_clip,
    )

    target_count = max(1, int(target_count))
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)
    clips: List[str] = []
    real_v = 0
    if cache_dir:
        for i in range(target_count + 4):
            cp = os.path.join(cache_dir, f"char_clip_{i:02d}.mp4")
            if os.path.exists(cp) and os.path.getsize(cp) > 35_000:
                clips.append(cp)
                real_v += 1
        if len(clips) >= target_count:
            _LAST_FETCH_STATS["real_video_count"] = real_v
            _LAST_FETCH_STATS["total_video_count"] = len(clips)
            return clips

    name = str(char.get("name") or "")
    loc = str(char.get("location_tag") or "")
    queries = [
        name,
        f"{name} documentary",
        loc,
        "historical newsreel archive",
        "ancient monument stone ruins",
        "vintage black and white crowd street",
        "archival war troops map",
        "historic palace architecture",
        "dramatic dark clouds storm timelapse",
        "old library books manuscript archive",
    ]
    cand_urls: List[str] = []
    for q in queries:
        if not q or len(cand_urls) >= target_count + 12:
            continue
        for u in _wikimedia_video_search_urls(q, limit=5):
            if u not in cand_urls:
                cand_urls.append(u)
    if len(cand_urls) < target_count + 2:
        for aq in (name, loc, "historical newsreel"):
            if not aq:
                continue
            for u in _archive_org_video_urls(aq, limit=4):
                if u not in cand_urls:
                    cand_urls.append(u)

    clips = []
    real_v = 0
    for u in cand_urls:
        if len(clips) >= target_count:
            break
        out_p = os.path.join(cache_dir or "/tmp", f"char_clip_{len(clips):02d}.mp4")
        if _trim_and_verify_video_clip(u, out_p, max_sec=8.0):
            clips.append(out_p)
            real_v += 1

    _LAST_FETCH_STATS["real_video_count"] = real_v
    _LAST_FETCH_STATS["total_video_count"] = len(clips)
    return clips


def _crop_cover_ken_burns(img: Image.Image, target_w: int, target_h: int, zoom: float = 1.0,
                          pan_x: float = 0.0, pan_y: float = 0.0) -> Image.Image:
    """Smooth cover resize with centered Ken Burns zoom + pan."""
    src_r = img.width / max(1.0, float(img.height))
    tgt_r = target_w / float(target_h)
    if src_r > tgt_r:
        nh = int(round(target_h * zoom))
        nw = int(round(nh * src_r))
    else:
        nw = int(round(target_w * zoom))
        nh = int(round(nw / src_r))
    scaled = img.resize((max(target_w, nw), max(target_h, nh)), Image.BILINEAR)
    cx = (scaled.width - target_w) * 0.5 + pan_x * max(0, (scaled.width - target_w) * 0.45)
    cy = (scaled.height - target_h) * 0.44 + pan_y * max(0, (scaled.height - target_h) * 0.40)
    x0 = int(max(0, min(scaled.width - target_w, cx)))
    y0 = int(max(0, min(scaled.height - target_h, cy)))
    return scaled.crop((x0, y0, x0 + target_w, y0 + target_h))


def _draw_corner_crosshairs(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int,
                            color=(238, 233, 222, 160), size: int = 16, width: int = 2) -> None:
    """Behance Swiss editorial corner registration brackets."""
    for cx, cy, sx, sy in [
        (x0, y0, 1, 1),
        (x1, y0, -1, 1),
        (x0, y1, 1, -1),
        (x1, y1, -1, -1),
    ]:
        draw.line([(cx, cy), (cx + sx * size, cy)], fill=color, width=width)
        draw.line([(cx, cy), (cx, cy + sy * size)], fill=color, width=width)


def _draw_edge_scrims(canvas: Image.Image) -> None:
    W, H = canvas.size
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(280):
        a = int(210 * ((1.0 - y / 280.0) ** 1.35))
        gd.line((0, y, W, y), fill=(6, 7, 10, a))
    for y in range(740):
        a = int(242 * ((y / 740.0) ** 1.25))
        gd.line((0, H - 740 + y, W, H - 740 + y), fill=(6, 7, 10, a))
    canvas.alpha_composite(grad)


def _build_minimal_grid_cover_rgba(char: Dict[str, Any], hero_plate: Image.Image) -> Image.Image:
    """
    Build a 1080x1920 Sunny-Day-inspired minimalist TikTok Grid Cover for Frame 0 ONLY (0.033s).
    Features full-bleed archival portrait, clean nested thin white frames inside the 3:4 grid
    safe area, and bold centered figure title near the bottom with zero extra clutter.
    """
    W, H = 1080, 1920
    bg_crop = _crop_cover_ken_burns(hero_plate, W, H, zoom=1.05, pan_x=0.0, pan_y=-0.06)
    canvas = bg_crop.convert("RGBA")

    # Subtle bottom gradient scrim so white title pops over any archival tone
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad, "RGBA")
    for y in range(620):
        a = int(215 * ((y / 620.0) ** 1.35))
        gd.line((0, H - 620 + y, W, H - 620 + y), fill=(6, 7, 10, a))
    canvas.alpha_composite(grad)

    d = ImageDraw.Draw(canvas, "RGBA")

    # Double nested thin white frames (placed inside TikTok 3:4 profile grid crop: y=260..1660)
    d.rounded_rectangle((56, 260, W - 56, H - 260), radius=26, outline=(255, 255, 255, 200), width=3)
    d.rounded_rectangle((78, 282, W - 78, H - 282), radius=20, outline=(255, 255, 255, 135), width=2)

    # Bold centered figure name only (bottom-center inside the nested frame)
    name = str(char.get("name", "ARCHIVE")).upper()
    name_parts = name.split()
    if len(name_parts) >= 2 and len(name) > 10:
        mid = len(name_parts) // 2
        name_lines = [" ".join(name_parts[:mid]), " ".join(name_parts[mid:])]
    else:
        name_lines = [name]

    max_tw = W - 210
    if len(name_lines) == 1:
        fn = _fit_font(d, name_lines[0], FONT_ANTON, max_tw, 138, 70)
        cy = 1455
        d.text((W // 2, cy + 5), name_lines[0], font=fn, fill=(0, 0, 0, 225),
               stroke_width=8, stroke_fill=(0, 0, 0, 225), anchor="mm")
        d.text((W // 2, cy), name_lines[0], font=fn, fill=(255, 255, 255, 255),
               stroke_width=4, stroke_fill=(10, 10, 14, 240), anchor="mm")
    else:
        f1 = _fit_font(d, name_lines[0], FONT_ANTON, max_tw, 124, 62)
        f2 = _fit_font(d, name_lines[1], FONT_ANTON, max_tw, 124, 62)
        f_min_sz = min(getattr(f1, "size", 96), getattr(f2, "size", 96))
        f_both = get_font(FONT_ANTON, f_min_sz)
        line_h = int(f_min_sz * 1.06)
        y0 = 1435 - line_h // 2
        for li, nl in enumerate(name_lines):
            cy = y0 + li * line_h
            d.text((W // 2, cy + 5), nl, font=f_both, fill=(0, 0, 0, 225),
                   stroke_width=8, stroke_fill=(0, 0, 0, 225), anchor="mm")
            d.text((W // 2, cy), nl, font=f_both, fill=(255, 255, 255, 255),
                   stroke_width=4, stroke_fill=(10, 10, 14, 240), anchor="mm")

    return canvas


def _build_poster_cover_rgba(char: Dict[str, Any], hero_plate: Image.Image) -> Image.Image:
    """
    Build the flagship 1080x1920 Behance Swiss Editorial Noir Poster Cover.
    Used BOTH as the saved 9:16 Cover JPEG AND Frame 0 of the MP4 video!
    """
    W, H = 1080, 1920
    accent = tuple(char.get("accent_rgb", (225, 45, 39)))
    sec = tuple(char.get("secondary_rgb", (223, 180, 86)))

    bg_crop = _crop_cover_ken_burns(hero_plate, W, H, zoom=1.06, pan_x=0.0, pan_y=-0.04)
    canvas = bg_crop.convert("RGBA")
    _draw_edge_scrims(canvas)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Swiss grid framing lines
    d.rectangle((48, 68, W - 48, H - 90), outline=(238, 233, 222, 42), width=2)
    _draw_corner_crosshairs(d, 48, 68, W - 48, H - 90, color=(*accent, 235), size=26, width=4)

    # Top Masthead Bar
    f_mono = get_font(FONT_MONO, 24)
    d.rectangle((72, 92, 72 + 14, 122), fill=(*accent, 255))
    d.text((100, 107), f"HISTORY UNSEALED ARCHIVES  •  {char.get('dossier_code', 'CASE // 001')}",
           font=f_mono, fill=(*IVORY, 240), anchor="lm")
    d.text((W - 72, 107), char.get("era_span", "HISTORY"), font=f_mono, fill=(*sec, 240), anchor="rm")
    d.line([(72, 146), (W - 72, 146)], fill=(238, 233, 222, 55), width=2)

    # Category pill
    cat_txt = str(char.get("category_tag", "HISTORICAL DOSSIER")).upper()
    f_cat = get_font(FONT_BOLD, 24)
    cw = d.textlength(cat_txt, font=f_cat) + 42
    d.rounded_rectangle((72, 174, 72 + cw, 220), radius=4, fill=(*accent, 245))
    d.text((72 + cw * 0.5, 197), cat_txt, font=f_cat, fill=(255, 255, 255, 255), anchor="mm")

    # Location pill in upper-mid right (always high contrast over any portrait photo)
    loc_txt = str(char.get("location_tag", "")).strip()
    if loc_txt:
        f_loc = get_font(FONT_MONO, 21)
        lw = d.textlength(loc_txt, font=f_loc) + 28
        d.rounded_rectangle((W - 72 - lw, 174, W - 72, 220), radius=4, fill=(10, 12, 18, 215),
                            outline=(238, 233, 222, 65), width=1)
        d.text((W - 72 - lw * 0.5, 197), loc_txt, font=f_loc, fill=(*IVORY, 235), anchor="mm")

    # Lower Editorial Title Stack (Bold Behance Typography!)
    name = str(char.get("name", "DOSSIER")).upper()
    name_parts = name.split()
    if len(name_parts) >= 2 and len(name) > 11:
        mid = len(name_parts) // 2
        name_lines = [" ".join(name_parts[:mid]), " ".join(name_parts[mid:])]
    else:
        name_lines = [name]

    y_cur = 1230 if len(name_lines) == 1 else 1135
    for nl in name_lines:
        fn = _fit_font(d, nl, FONT_ANTON, W - 144, 152, 72)
        d.text((74, y_cur + 5), nl, font=fn, fill=(0, 0, 0, 210), anchor="la")
        d.text((74, y_cur), nl, font=fn, fill=(*IVORY, 255), anchor="la")
        y_cur += int(getattr(fn, "size", 120) * 1.02)

    # Accent strike divider
    d.rectangle((74, y_cur + 14, 240, y_cur + 24), fill=(*accent, 255))
    d.line([(256, y_cur + 19), (W - 74, y_cur + 19)], fill=(238, 233, 222, 65), width=2)

    # Thesis subtitle
    sub = str(char.get("subtitle", "")).upper()
    f_sub = get_font(FONT_BLACK, 34)
    sub_lines = _wrap_lines(d, sub, f_sub, W - 150, max_lines=2)
    sy = y_cur + 46
    for sl in sub_lines:
        d.text((74, sy), sl, font=f_sub, fill=(*sec, 255), anchor="la")
        sy += 44

    # 3-Column Editorial KPI Footer
    stats = list(char.get("stats_dossier") or [])[:3]
    if stats:
        fy0 = 1588
        d.line([(74, fy0), (W - 74, fy0)], fill=(238, 233, 222, 65), width=2)
        col_w = (W - 148) / max(1, len(stats))
        for si, st in enumerate(stats):
            sx = int(74 + si * col_w)
            if si > 0:
                d.line([(sx, fy0 + 18), (sx, fy0 + 116)], fill=(238, 233, 222, 40), width=2)
            d.text((sx + 14, fy0 + 26), str(st.get("label", "")).upper(), font=get_font(FONT_MONO, 21),
                   fill=(*MUTED_IVORY, 230), anchor="la")
            d.text((sx + 14, fy0 + 62), str(st.get("value", "")).upper(), font=get_font(FONT_BLACK, 42),
                   fill=(*IVORY, 255), anchor="la")

    # Bottom archival stamp
    d.text((W // 2, H - 128), "HISTORY UNSEALED ARCHIVES  •  SWISS EDITORIAL EDITION",
           font=get_font(FONT_MONO, 20), fill=(*MUTED_IVORY, 210), anchor="mm")
    return canvas


def render_character_cover_9x16(char: Dict[str, Any], out_jpg: str, cache_dir: str | None = None) -> str:
    """Render and save a unique 1080x1920 Behance Poster Cover JPEG."""
    all_plates = fetch_character_archive_plates(char, cache_dir=cache_dir, include_portrait=True)
    cover_portrait = all_plates[-1]
    cover_rgba = _build_poster_cover_rgba(char, cover_portrait)
    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    cover_rgba.convert("RGB").save(out_jpg, "JPEG", quality=93, optimize=True, progressive=True)
    return out_jpg


def _draw_behance_captions(
    draw: ImageDraw.ImageDraw,
    words: List[dict],
    t: float,
    accent_rgb: Tuple[int, int, int],
    cx: int = 540,
    cy: int = 1515,
    caption_style: str = "dark_pill",
    sec_rgb: Tuple[int, int, int] = (223, 180, 86),
) -> None:
    """Crisp Behance Swiss kinetic captions with 4 distinct template styles synced to WordBoundary."""
    if not words:
        return
    active_idx = -1
    for i, w in enumerate(words):
        if w["start"] - 0.03 <= t <= w["end"] + 0.16:
            active_idx = i
            break
    if active_idx < 0:
        return

    chunk_n = 3
    chunk_start = (active_idx // chunk_n) * chunk_n
    chunk = words[chunk_start:min(len(words), chunk_start + chunk_n)]
    toks = [str(w["word"]).strip().upper() for w in chunk]
    f = get_font(FONT_BLACK, 58)
    max_w = 900
    line_str = " ".join(toks)
    if draw.textlength(line_str, font=f) > max_w:
        f = _fit_font(draw, line_str, FONT_BLACK, max_w, 58, 34)

    sp_w = draw.textlength(" ", font=f)
    widths = [draw.textlength(tk, font=f) for tk in toks]
    total_w = sum(widths) + sp_w * max(0, len(toks) - 1)

    pad_x, pad_y = 26, 18
    if caption_style == "editorial_bar":
        draw.rectangle((48, cy - 52, 1032, cy + 52), fill=(8, 10, 15, 212))
        draw.rectangle((48, cy - 52, 60, cy + 52), fill=(*accent_rgb, 255))
        draw.line([(48, cy + 52), (1032, cy + 52)], fill=(*sec_rgb, 180), width=2)
    elif caption_style == "brutalist_box":
        draw.rectangle(
            (cx - total_w * 0.5 - pad_x - 4, cy - 42 - pad_y, cx + total_w * 0.5 + pad_x + 4, cy + 42 + pad_y),
            fill=(10, 11, 16, 224), outline=(*accent_rgb, 235), width=3,
        )
    elif caption_style == "solid_highlight":
        draw.rounded_rectangle(
            (cx - total_w * 0.5 - pad_x, cy - 40 - pad_y, cx + total_w * 0.5 + pad_x, cy + 40 + pad_y),
            radius=8, fill=(8, 9, 14, 208), outline=(238, 233, 222, 48), width=2,
        )
    else:
        draw.rounded_rectangle(
            (cx - total_w * 0.5 - pad_x, cy - 40 - pad_y, cx + total_w * 0.5 + pad_x, cy + 40 + pad_y),
            radius=10, fill=(6, 7, 10, 198), outline=(238, 233, 222, 38), width=2,
        )

    cur_x = cx - total_w * 0.5
    for i, (tk, tw) in enumerate(zip(toks, widths)):
        is_spoken = (chunk_start + i) == active_idx
        if caption_style == "solid_highlight" and is_spoken:
            draw.rounded_rectangle((cur_x - 8, cy - 36, cur_x + tw + 8, cy + 36), radius=6, fill=(*accent_rgb, 245))
            draw.text((cur_x, cy), tk, font=f, fill=(255, 255, 255, 255), anchor="lm")
        else:
            col = (*accent_rgb, 255) if is_spoken else (*IVORY, 255)
            draw.text((cur_x, cy + 3), tk, font=f, fill=(0, 0, 0, 220), stroke_width=6, stroke_fill=(0, 0, 0, 220), anchor="lm")
            draw.text((cur_x, cy), tk, font=f, fill=col, stroke_width=3, stroke_fill=(6, 7, 10, 245), anchor="lm")
        cur_x += tw + sp_w


def _build_grain_tiles(seed: int = 42, count: int = 4, w: int = 540, h: int = 960) -> List[np.ndarray]:
    rng = np.random.default_rng(seed)
    tiles = []
    for _ in range(count):
        g = rng.integers(-11, 12, size=(h, w, 1), dtype=np.int16)
        tiles.append(np.repeat(g, 3, axis=2))
    return tiles


def _format_year(y: int) -> str:
    return f"{abs(y)} BCE" if y < 0 else str(y)


def compute_synced_beat_schedule(
    char: Dict[str, Any],
    words: List[dict],
    t_hook_end: float,
    total_dur: float,
) -> Tuple[List[float], float]:
    """
    Synchronize the 5 historical archival beats + finale verdict directly to spoken WordBoundary
    timestamps so images, timeline nodes, and voice narration transition with zero decalage.
    Returns (beat_starts_len_5, t_verdict_start).
    """
    default_verdict = max(t_hook_end + 10.0, total_dur - 6.2)
    default_span = max(1.0, default_verdict - t_hook_end)
    default_starts = [t_hook_end + i * (default_span / 5.0) for i in range(5)]
    if not words or len(words) < 12:
        return default_starts, default_verdict

    # Collect spoken sentence-start timestamps
    sent_starts = [max(t_hook_end, float(words[0].get("start", t_hook_end)))]
    for i in range(len(words) - 1):
        w_txt = str(words[i].get("word", "")).strip()
        if w_txt.endswith((".", "!", "?")) and not w_txt.upper().startswith(("ST.", "DR.", "MR.")):
            sent_starts.append(float(words[i + 1].get("start", t_hook_end)))

    # Try exact anchor word match against character beat opening phrases first
    def _find_phrase_time(phrase: str, min_t: float) -> float | None:
        toks = [re.sub(r"[^a-z0-9]", "", t.lower()) for t in str(phrase or "").split()[:4]]
        toks = [t for t in toks if t]
        if len(toks) < 2:
            return None
        for idx in range(len(words) - 1):
            t_cur = float(words[idx].get("start", 0.0))
            if t_cur < min_t:
                continue
            w0 = re.sub(r"[^a-z0-9]", "", str(words[idx].get("word", "")).lower())
            w1 = re.sub(r"[^a-z0-9]", "", str(words[idx + 1].get("word", "")).lower())
            if w0 == toks[0] and w1 == toks[1]:
                return t_cur
        return None

    anchors = [
        char.get("rise_mechanics", ""),
        char.get("turning_point", ""),
        char.get("fatal_blunder", ""),
        char.get("collapse_verdict", ""),
        char.get("cta_question", ""),
    ]
    found: List[float] = [t_hook_end]
    last_t = t_hook_end + 4.0
    all_matched = True
    for anc in anchors:
        mt = _find_phrase_time(anc, last_t)
        if mt is None:
            all_matched = False
            break
        found.append(mt)
        last_t = mt + 3.0

    if all_matched and len(found) == 6:
        t_v = min(total_dur - 4.8, max(t_hook_end + 12.0, found[5]))
        starts = found[:5]
        # Ensure strictly increasing with >= 3.5s per beat
        for bi in range(1, 5):
            starts[bi] = max(starts[bi - 1] + 3.5, min(t_v - (5 - bi) * 3.5, starts[bi]))
        return starts, t_v

    # Fallback when LLM rewrites sentences: distribute sentence boundaries cleanly across 5 beats + verdict
    if len(sent_starts) >= 6:
        t_v = min(total_dur - 4.8, max(t_hook_end + 12.0, sent_starts[-2] if len(sent_starts) >= 8 else sent_starts[-1]))
        body_sents = [s for s in sent_starts if t_hook_end + 2.5 < s < t_v - 3.0]
        if len(body_sents) >= 4:
            idxs = [int(round(k * (len(body_sents) - 1) / 3.0)) for k in range(4)]
            starts = [t_hook_end] + [body_sents[j] for j in idxs]
            for bi in range(1, 5):
                starts[bi] = max(starts[bi - 1] + 3.5, min(t_v - (5 - bi) * 3.5, starts[bi]))
            return starts, t_v

    return default_starts, default_verdict


def _draw_timeline_scrubber(
    d: ImageDraw.ImageDraw,
    W: int,
    beat_idx: int,
    is_verdict: bool,
    u_story: float,
    accent: Tuple[int, int, int],
    sec: Tuple[int, int, int],
    timeline_style: str = "nodes",
) -> None:
    rail_x0, rail_x1, rail_y = 84, W - 84, 1304
    if timeline_style == "segmented_bars":
        seg_w = (rail_x1 - rail_x0 - 40) // 5
        for ni in range(5):
            sx0 = rail_x0 + ni * (seg_w + 10)
            active = ni <= beat_idx or is_verdict
            col = (*accent, 255) if active else (45, 50, 62, 220)
            d.rounded_rectangle((sx0, rail_y - 7, sx0 + seg_w, rail_y + 7), radius=4, fill=col)
    elif timeline_style == "tick_ruler":
        d.line([(rail_x0, rail_y), (rail_x1, rail_y)], fill=(238, 233, 222, 85), width=2)
        for ti in range(21):
            tx = int(rail_x0 + (rail_x1 - rail_x0) * (ti / 20.0))
            th = 14 if ti % 5 == 0 else 7
            d.line([(tx, rail_y - th), (tx, rail_y + th)], fill=(*sec, 200 if ti % 5 == 0 else 90), width=2)
        px = int(rail_x0 + (rail_x1 - rail_x0) * (1.0 if is_verdict else u_story))
        d.polygon([(px, rail_y - 16), (px - 9, rail_y - 28), (px + 9, rail_y - 28)], fill=(*accent, 255))
    elif timeline_style == "step_pills":
        f_num = get_font(FONT_MONO, 19)
        for ni in range(5):
            nx = int(rail_x0 + (rail_x1 - rail_x0) * (ni / 4.0))
            cur = (ni == beat_idx and not is_verdict)
            done = ni < beat_idx or is_verdict
            bg = (*accent, 255) if cur else ((*sec, 210) if done else (24, 28, 36, 220))
            fg = (255, 255, 255, 255) if cur else ((10, 12, 16, 255) if done else (*MUTED_IVORY, 200))
            d.rounded_rectangle((nx - 24, rail_y - 15, nx + 24, rail_y + 15), radius=15, fill=bg, outline=(*IVORY, 140), width=1)
            d.text((nx, rail_y), f"0{ni+1}", font=f_num, fill=fg, anchor="mm")
    else:
        d.line([(rail_x0, rail_y), (rail_x1, rail_y)], fill=(238, 233, 222, 60), width=3)
        prog_x = int(rail_x0 + (rail_x1 - rail_x0) * (1.0 if is_verdict else u_story))
        d.line([(rail_x0, rail_y), (prog_x, rail_y)], fill=(*accent, 255), width=4)
        for ni in range(5):
            nx = int(rail_x0 + (rail_x1 - rail_x0) * (ni / 4.0))
            active_node = ni <= beat_idx or is_verdict
            r_node = 9 if ni == beat_idx and not is_verdict else 6
            col_n = (*accent, 255) if active_node else (45, 50, 62, 255)
            d.ellipse((nx - r_node, rail_y - r_node, nx + r_node, rail_y + r_node),
                      fill=col_n, outline=(*IVORY, 220), width=2)


def render_character_9x16(
    char: Dict[str, Any],
    words: List[dict],
    mixed_audio_path: str,
    total_dur: float,
    out_mp4: str,
    fps: int = 30,
    cache_dir: str | None = None,
    cta_label: str = "NEXT DOSSIER TOMORROW  •  FOLLOW",
    montage_template: Dict[str, Any] | None = None,
) -> str:
    """
    Render a 64-72s 1080x1920 @ 30fps Behance Swiss Editorial Noir documentary montage.
    Supports 20 distinct montage templates so consecutive episodes never repeat visually.
    """
    t0_wall = time.time()
    W, H = 1080, 1920
    tpl = montage_template or select_montage_template(char.get("id", "archive"))
    accent = tuple(tpl.get("accent_rgb", char.get("accent_rgb", (225, 45, 39))))
    sec = tuple(tpl.get("sec_rgb", char.get("secondary_rgb", (223, 180, 86))))
    bg_tint = tuple(tpl.get("bg_tint_rgb", (10, 11, 15)))
    beat_order = list(tpl.get("beat_order") or ["split_rail", "offset_card", "cinemascope", "dual_fracture", "tall_portrait"])
    caption_style = str(tpl.get("caption_style") or "dark_pill")
    timeline_style = str(tpl.get("timeline_style") or "nodes")
    texture_mode = str(tpl.get("texture_mode") or "grain_35mm")
    kb_dir = int(tpl.get("kb_direction") or 1)
    transition_fx = str(tpl.get("transition_fx") or "shutter_flash")

    beats = list(char.get("timeline_beats") or [])
    while len(beats) < 5:
        beats.append({"year": 1900, "phase": "ARCHIVE", "headline": char["name"], "metric": "INDEX", "pct": 50})

    all_plates = fetch_character_archive_plates(char, cache_dir=cache_dir, include_portrait=True, target_count=30)
    plates = all_plates[:-1]
    cover_portrait = all_plates[-1]
    # Load any available real public-domain archival video clips to interleave dynamically
    video_clips = fetch_character_video_clips(char, cache_dir=cache_dir, target_count=10)
    clip_pil_cache: Dict[int, List[Image.Image]] = {}
    for c_i, vp in enumerate(video_clips[:10]):
        try:
            cap_v = cv2.VideoCapture(vp)
            c_frames: List[Image.Image] = []
            while len(c_frames) < 90:
                ok_v, fr_v = cap_v.read()
                if not ok_v:
                    break
                rgb_v = cv2.cvtColor(fr_v, cv2.COLOR_BGR2RGB)
                c_frames.append(_grade_archival_noir(Image.fromarray(rgb_v), accent_rgb=accent))
            cap_v.release()
            if c_frames:
                clip_pil_cache[c_i] = c_frames
        except Exception:
            pass

    # Pre-build tinted blurred dark backdrop textures from 5 representative plates
    tint_overlay = Image.new("RGB", (W, H), bg_tint)
    blurred_bgs = []
    for bi_bg in range(5):
        pl = plates[(bi_bg * max(1, len(plates) // 5)) % len(plates)]
        bg = _crop_cover_ken_burns(pl, W, H, zoom=1.15).filter(ImageFilter.GaussianBlur(radius=22))
        bg = ImageEnhance.Brightness(bg).enhance(0.24)
        bg = Image.blend(bg, tint_overlay, alpha=0.45)
        blurred_bgs.append(bg)

    grain_tiles = _build_grain_tiles(seed=sum(ord(c) for c in char["id"]) % 9999)
    frame0_cover_bgr = cv2.cvtColor(
        np.array(_build_minimal_grid_cover_rgba(char, cover_portrait).convert("RGB")),
        cv2.COLOR_RGB2BGR,
    )

    cover_frames = max(1, int(round(0.50 * fps)))
    t_hook_end = cover_frames / float(fps)
    beat_starts, t_verdict_start = compute_synced_beat_schedule(char, words, t_hook_end, total_dur)
    beat_ends = beat_starts[1:] + [t_verdict_start]
    story_span = max(1.0, t_verdict_start - t_hook_end)
    total_frames = int(round(total_dur * fps))

    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
        "-i", mixed_audio_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1",
        "-g", str(max(12, int(fps))), "-keyint_min", str(max(12, int(fps))),
        "-preset", "veryfast", "-crf", "23", "-maxrate", "5500k", "-bufsize", "11000k", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-map_metadata", "-1", "-fflags", "+bitexact",
        "-shortest", "-movflags", "+faststart", out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    # Pre-allocated rotated vertical dossier strip
    f_vert = get_font(FONT_MONO, 19)
    vert_txt = f"{char.get('dossier_code', 'CASE')}  //  {char.get('location_tag', '')}  //  HISTORY UNSEALED ARCHIVES"
    vert_strip = Image.new("RGBA", (920, 44), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vert_strip)
    vd.text((10, 22), vert_txt, font=f_vert, fill=(*MUTED_IVORY, 200), anchor="lm")
    vert_rot = vert_strip.rotate(90, expand=True)

    try:
        for fidx in range(total_frames):
            # Hold clean minimalist TikTok Grid Cover for first 0.50s (15 frames @ 30fps)
            # so Buffer thumbnailOffset=0 AND TikTok auto-cover/ingest sampling ALWAYS capture the cover!
            if fidx < cover_frames:
                proc.stdin.write(frame0_cover_bgr.tobytes())
                continue

            t = fidx / float(fps)

            is_verdict = t >= t_verdict_start
            u_story = min(1.0, max(0.0, (t - t_hook_end) / story_span))
            beat_idx = 4
            for bi in range(5):
                if t < beat_ends[bi]:
                    beat_idx = bi
                    break
            b0, b1 = beat_starts[beat_idx], max(beat_starts[beat_idx] + 0.1, beat_ends[beat_idx])
            beat_u = min(1.0, max(0.0, (t - b0) / (b1 - b0)))
            beat = beats[beat_idx]
            # Rapid dynamic sub-cuts every ~2.1s across all 30+ archival photos & real video clips!
            sub_cut_idx = int(t / 2.1)
            if clip_pil_cache and (sub_cut_idx % 3 == 1):
                c_list = list(clip_pil_cache.values())
                c_frames = c_list[(sub_cut_idx // 3) % len(c_list)]
                plate = c_frames[fidx % len(c_frames)]
            else:
                plate = plates[sub_cut_idx % len(plates)]

            # Base dark atmospheric backdrop
            canvas = blurred_bgs[beat_idx % len(blurred_bgs)].copy().convert("RGBA")
            d = ImageDraw.Draw(canvas, "RGBA")

            # Subtle persistent Swiss editorial grid lines
            d.line([(56, 232), (W - 56, 232)], fill=(238, 233, 222, 48), width=2)
            d.line([(56, 1340), (W - 56, 1340)], fill=(238, 233, 222, 42), width=2)

            # Interpolate animated year ticker smoothly inside current beat
            y_cur = int(beat.get("year", 1900))
            if beat_idx < 4:
                y_next = int(beats[beat_idx + 1].get("year", y_cur))
                disp_year = int(round(y_cur + (y_next - y_cur) * (beat_u ** 2.2)))
            else:
                disp_year = y_cur

            # 2) Top Behance Masthead (y=88..224)
            d.rectangle((56, 98, 68, 126), fill=(*accent, 255))
            d.text((84, 112), f"{char['name']}  //  {beat.get('phase', 'ARCHIVE').upper()}",
                   font=get_font(FONT_MONO, 23), fill=(*IVORY, 235), anchor="lm")
            d.text((W - 56, 112), _format_year(disp_year),
                   font=get_font(FONT_ANTON, 58), fill=(*sec, 255), anchor="rm")
            d.text((56, 178), str(beat.get("headline", "")).upper(),
                   font=_fit_font(d, str(beat.get("headline", "")).upper(), FONT_BLACK, W - 120, 38, 24),
                   fill=(*IVORY, 248), anchor="lm")

            # 3) Beat-Specific Template Choreography (7 Layout Archetypes x 20 Templates)
            ease_b = _ease_out(min(1.0, beat_u * 2.4))
            kb_zoom = (1.04 + 0.14 * beat_u) if kb_dir >= 0 else (1.20 - 0.14 * beat_u)
            kb_pan_x = math.sin(beat_u * math.pi) * (0.35 if (beat_idx + (0 if kb_dir >= 0 else 1)) % 2 == 0 else -0.35)
            layout_kind = "verdict" if is_verdict else beat_order[beat_idx % len(beat_order)]

            if layout_kind == "verdict":
                # Finale Verdict Plate + 3-Pillar Summary + Follow CTA
                vu = min(1.0, (t - t_verdict_start) / max(0.5, total_dur - t_verdict_start))
                win_w, win_h = 880, 620
                crop_p = _crop_cover_ken_burns(cover_portrait, win_w, win_h, zoom=1.10 - 0.08 * vu, pan_y=-0.65)
                canvas.paste(crop_p, (100, 290))
                d.rectangle((100, 290, 980, 910), outline=(*sec, 220), width=3)
                _draw_corner_crosshairs(d, 100, 290, 980, 910, color=(*accent, 255), size=22, width=4)

                # 3-pillar dossier summary cards
                stats = list(char.get("stats_dossier") or [])[:3]
                card_y0, card_y1 = 960, 1125
                cw_each = 280
                for si, st in enumerate(stats):
                    cx0 = 100 + si * 300
                    d.rounded_rectangle((cx0, card_y0, cx0 + cw_each, card_y1), radius=8,
                                        fill=(14, 16, 22, 235), outline=(238, 233, 222, 55), width=2)
                    d.text((cx0 + 22, card_y0 + 38), str(st.get("label", "")).upper(),
                           font=get_font(FONT_MONO, 21), fill=(*MUTED_IVORY, 230), anchor="lm")
                    d.text((cx0 + 22, card_y0 + 104), str(st.get("value", "")).upper(),
                           font=get_font(FONT_BLACK, 42), fill=(*(sec if si == 1 else IVORY), 255), anchor="lm")

                # High-contrast Behance Follow CTA Pill
                pulse_a = int(225 + 30 * math.sin(t * 5.0))
                d.rounded_rectangle((140, 1175, W - 140, 1265), radius=45,
                                    fill=(*accent, pulse_a), outline=(*IVORY, 210), width=2)
                d.text((W // 2, 1220), cta_label, font=get_font(FONT_BLACK, 33),
                       fill=(255, 255, 255, 255), anchor="mm")

            elif layout_kind == "split_rail":
                # Brutalist Split Portrait Frame + Vertical Dossier Rail
                slide_y = int((1.0 - ease_b) * 32)
                fx0, fy0, fw, fh = 128, 286 + slide_y, 856, 860
                crop_p = _crop_cover_ken_burns(plate, fw, fh, zoom=kb_zoom, pan_x=kb_pan_x)
                canvas.paste(crop_p, (fx0, fy0))
                d.rectangle((fx0, fy0, fx0 + fw, fy0 + fh), outline=(*IVORY, 195), width=2)
                _draw_corner_crosshairs(d, fx0, fy0, fx0 + fw, fy0 + fh, color=(*accent, 255), size=24, width=4)
                canvas.alpha_composite(vert_rot, (58, 286))
                pct = int(beat.get("pct", 50) * ease_b)
                d.rectangle((fx0, fy0 + fh + 26, fx0 + fw, fy0 + fh + 114), fill=(12, 14, 20, 235),
                            outline=(238, 233, 222, 48), width=2)
                d.text((fx0 + 24, fy0 + fh + 70), f"{beat.get('metric', 'INDEX')}",
                       font=get_font(FONT_MONO, 24), fill=(*MUTED_IVORY, 230), anchor="lm")
                d.text((fx0 + fw - 24, fy0 + fh + 70), f"{pct}%",
                       font=get_font(FONT_BLACK, 44), fill=(*accent, 255), anchor="rm")

            elif layout_kind == "offset_card":
                # Elevated Dossier Card + Animated Progress Gauge
                fw, fh = 880, 740
                fx0, fy0 = 100, 284
                d.rectangle((fx0 + 18, fy0 + 18, fx0 + fw + 18, fy0 + fh + 18), fill=(*accent, 145))
                crop_p = _crop_cover_ken_burns(plate, fw, fh, zoom=kb_zoom, pan_x=kb_pan_x)
                canvas.paste(crop_p, (fx0, fy0))
                d.rectangle((fx0, fy0, fx0 + fw, fy0 + fh), outline=(*IVORY, 220), width=3)
                bar_y = fy0 + fh + 54
                d.text((fx0, bar_y), str(beat.get("metric", "RISE")).upper(),
                       font=get_font(FONT_MONO, 24), fill=(*IVORY, 230), anchor="lm")
                pct = int(beat.get("pct", 70) * ease_b)
                d.text((fx0 + fw, bar_y), f"{pct}%", font=get_font(FONT_BLACK, 46),
                       fill=(*sec, 255), anchor="rm")
                d.rectangle((fx0, bar_y + 38, fx0 + fw, bar_y + 62), fill=(26, 30, 38, 230),
                            outline=(238, 233, 222, 45), width=2)
                fill_w = max(8, int(fw * (pct / 100.0)))
                d.rectangle((fx0, bar_y + 38, fx0 + fill_w, bar_y + 62), fill=(*accent, 255))

            elif layout_kind == "cinemascope":
                # Cinemascope 2.39:1 Letterbox Archival Strip + Ghost Year
                ghost_layer = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
                gd = ImageDraw.Draw(ghost_layer, "RGBA")
                gd.text((W // 2, 130), _format_year(y_cur), font=get_font(FONT_ANTON, 240),
                        fill=(238, 233, 222, 34), anchor="mm")
                canvas.alpha_composite(ghost_layer, (0, 238))
                fw, fh = 968, 430
                fx0, fy0 = 56, 460
                crop_p = _crop_cover_ken_burns(plate, fw, fh, zoom=kb_zoom, pan_x=kb_pan_x)
                canvas.paste(crop_p, (fx0, fy0))
                d.rectangle((fx0, fy0, fx0 + fw, fy0 + fh), outline=(*sec, 235), width=3)
                _draw_corner_crosshairs(d, fx0, fy0, fx0 + fw, fy0 + fh, color=(*accent, 255), size=20, width=4)
                d.rounded_rectangle((56, 940, W - 56, 1185), radius=8, fill=(13, 15, 21, 235),
                                    outline=(238, 233, 222, 50), width=2)
                d.rectangle((56, 940, 72, 1185), fill=(*sec, 255))
                d.text((104, 995), f"ARCHIVE METRIC  //  {beat.get('metric', 'PEAK').upper()}",
                       font=get_font(FONT_MONO, 22), fill=(*MUTED_IVORY, 235), anchor="lm")
                d.text((104, 1085), f"{int(beat.get('pct', 90) * ease_b)}% HISTORICAL INDEX",
                       font=get_font(FONT_BLACK, 52), fill=(*IVORY, 255), anchor="lm")

            elif layout_kind == "dual_fracture":
                # Dual Asymmetric Fracture Crops
                fw1, fh1 = 620, 760
                crop1 = _crop_cover_ken_burns(plate, fw1, fh1, zoom=kb_zoom, pan_x=kb_pan_x)
                canvas.paste(crop1, (68, 290))
                d.rectangle((68, 290, 68 + fw1, 290 + fh1), outline=(*IVORY, 200), width=2)
                fw2, fh2 = 310, 480
                crop2 = _crop_cover_ken_burns(plates[(beat_idx + 1) % len(plates)], fw2, fh2, zoom=1.18 - 0.1 * beat_u)
                canvas.paste(crop2, (710, 420))
                d.rectangle((710, 420, 710 + fw2, 420 + fh2), outline=(*accent, 235), width=3)
                d.rounded_rectangle((710, 290, 1020, 388), radius=6, fill=(*accent, 235))
                d.text((865, 339), str(beat.get("phase", "PIVOT")).upper()[:14], font=get_font(FONT_BLACK, 26),
                       fill=(255, 255, 255, 255), anchor="mm")
                d.rounded_rectangle((68, 1092, 1012, 1218), radius=6, fill=(13, 15, 21, 235),
                                    outline=(*accent, 140), width=2)
                d.text((98, 1155), f"{beat.get('metric', 'STRAIN')}: {int(beat.get('pct', 85) * ease_b)}%",
                       font=get_font(FONT_BLACK, 44), fill=(*accent, 255), anchor="lm")

            elif layout_kind == "museum_passepartout":
                # Museum Gallery Matted Passepartout Frame
                d.rectangle((72, 276, W - 72, 1228), fill=(236, 230, 218, 238))
                d.rectangle((88, 292, W - 88, 1212), outline=(22, 24, 30, 180), width=2)
                crop_p = _crop_cover_ken_burns(plate, 860, 770, zoom=kb_zoom, pan_x=kb_pan_x)
                canvas.paste(crop_p, (110, 316))
                d.rectangle((110, 316, 970, 1086), outline=(14, 16, 20, 255), width=3)
                d.text((112, 1132), f"PLATE // 0{beat_idx + 1}  •  {str(beat.get('metric', 'INDEX')).upper()}",
                       font=get_font(FONT_MONO, 22), fill=(36, 38, 46, 230), anchor="lm")
                d.text((968, 1150), f"{int(beat.get('pct', 60) * ease_b)}%",
                       font=get_font(FONT_BLACK, 44), fill=(*accent, 255), anchor="rm")

            elif layout_kind == "brutalist_banner":
                # Full-Width Brutalist Upper Frame + Bold Accent Diagnostic Banner
                fw, fh = 968, 690
                fx0, fy0 = 56, 280
                crop_p = _crop_cover_ken_burns(plate, fw, fh, zoom=kb_zoom, pan_x=kb_pan_x)
                canvas.paste(crop_p, (fx0, fy0))
                d.rectangle((fx0, fy0, fx0 + fw, fy0 + fh), outline=(*IVORY, 210), width=3)
                d.rectangle((fx0, fy0 + fh + 26, fx0 + fw, fy0 + fh + 195), fill=(*accent, 235))
                d.text((fx0 + 32, fy0 + fh + 74), f"{beat.get('phase', 'DOSSIER').upper()}  •  {_format_year(y_cur)}",
                       font=get_font(FONT_MONO, 23), fill=(255, 255, 255, 235), anchor="lm")
                d.text((fx0 + 32, fy0 + fh + 140), f"{beat.get('metric', 'IMPACT').upper()} — {int(beat.get('pct', 75) * ease_b)}%",
                       font=get_font(FONT_BLACK, 46), fill=(255, 255, 255, 255), anchor="lm")

            else:
                # tall_portrait: Stark Tall Portrait + Final Metric
                fw, fh = 840, 820
                fx0, fy0 = 120, 288
                crop_p = _crop_cover_ken_burns(plate, fw, fh, zoom=kb_zoom, pan_x=kb_pan_x * 0.5)
                canvas.paste(crop_p, (fx0, fy0))
                d.rectangle((fx0, fy0, fx0 + fw, fy0 + fh), outline=(*accent, 220), width=3)
                _draw_corner_crosshairs(d, fx0, fy0, fx0 + fw, fy0 + fh, color=(*IVORY, 230), size=24, width=3)
                d.rectangle((fx0, fy0 + fh + 26, fx0 + fw, fy0 + fh + 114), fill=(12, 14, 20, 235),
                            outline=(*accent, 160), width=2)
                d.text((fx0 + 26, fy0 + fh + 70), str(beat.get("metric", "FINAL")).upper(),
                       font=get_font(FONT_MONO, 24), fill=(*MUTED_IVORY, 235), anchor="lm")
                d.text((fx0 + fw - 26, fy0 + fh + 70), f"{int(beat.get('pct', 5))}%",
                       font=get_font(FONT_BLACK, 44), fill=(*sec, 255), anchor="rm")

            # Subtle beat-boundary transition FX (first 0.22s of beats 1..4)
            dt_beat = t - b0
            if beat_idx > 0 and not is_verdict and 0.0 <= dt_beat <= 0.22:
                tu = 1.0 - (dt_beat / 0.22)
                if transition_fx == "shutter_flash":
                    d.rectangle((0, 0, W, H), fill=(245, 242, 234, int(90 * tu)))
                elif transition_fx == "accent_wipe":
                    wipe_w = int(W * tu)
                    d.rectangle((0, 234, wipe_w, 246), fill=(*accent, 235))
                elif transition_fx == "iris_dim":
                    d.rectangle((0, 0, W, H), fill=(6, 7, 10, int(130 * tu)))

            # 4) Live Template Timeline Scrubber (y=1304)
            _draw_timeline_scrubber(d, W, beat_idx, is_verdict, u_story, accent, sec, timeline_style=timeline_style)

            # 5) Kinetic Word-by-Word Captions (Safe Zone y=1500)
            _draw_behance_captions(d, words, t, accent_rgb=accent, cx=W // 2, cy=1500, caption_style=caption_style, sec_rgb=sec)

            # 6) Template Film / Microfilm Texture Overlay
            rgb = np.array(canvas.convert("RGB"), dtype=np.int16)
            if texture_mode == "scanlines":
                rgb[::4, :, :] = np.clip(rgb[::4, :, :] - 14, 0, 255)
                gt = cv2.resize(grain_tiles[fidx % len(grain_tiles)], (W, H), interpolation=cv2.INTER_NEAREST)
                rgb = np.clip(rgb + (gt // 2), 0, 255).astype(np.uint8)
            elif texture_mode == "clean_gallery":
                rgb = np.clip(rgb, 0, 255).astype(np.uint8)
            elif texture_mode == "vignette_grain":
                gt = cv2.resize(grain_tiles[fidx % len(grain_tiles)], (W, H), interpolation=cv2.INTER_NEAREST)
                rgb = np.clip(rgb + gt, 0, 255).astype(np.uint8)
            else:
                gt = cv2.resize(grain_tiles[fidx % len(grain_tiles)], (W, H), interpolation=cv2.INTER_NEAREST)
                rgb = np.clip(rgb + gt, 0, 255).astype(np.uint8)
            bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
            proc.stdin.write(bgr.tobytes())

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg character render failed with exit code {ret}")
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise

    print(f"[CHARACTER RENDERER] Rendered {total_frames} frames ({total_dur:.1f}s) in {time.time() - t0_wall:.1f}s -> {out_mp4}")
    return out_mp4
