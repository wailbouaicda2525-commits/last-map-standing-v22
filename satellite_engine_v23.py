"""
satellite_engine_v23.py — Last Map Standing V23 GEO-CINEMA SATELLITE ENGINE.
Upgrades Last Map Standing to viral @geomapstories-grade full-bleed satellite cartography:
  - 4 bundled ultra-sharp Esri World Imagery Mercator satellite maps (0.00px GeoJSON border alignment!)
  - Multi-pass OpenCV neon bloom glow (electric cyan, crimson alert, imperial gold) over real terrain
  - Smooth damped cinematic camera pan & zoom across continents, states, and cities
  - Animated dashed curved city-to-city route arcs + glowing beacon dots + 3D-stroked city names
  - Automatic real documentary photo Polaroid pop-ups + 2.4s full-screen B-Roll cutaway (Pixabay / Wikimedia Commons $0/mo!)
  - Crisp vector icons + giant glowing stat numbers + clean floating cinema captions
"""
import io
import json
import math
import os
import re
import urllib.parse
import urllib.request

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from map_geometry_v22 import (
    BASE_DIR,
    MAPS_DIR,
    FONT_ANTON,
    FONT_BLACK,
    FONT_BOLD,
    FONT_MONO,
    get_font,
)

# Exact Web Mercator bounding boxes matching our bundled maps/sat_*_merc.jpg files!
SAT_CONFIGS = {
    "us_states": {
        "file": "sat_us_merc.jpg",
        "lon0": -135.0, "lon1": -58.0, "lat0": 18.0, "lat1": 56.0,
        "default_center": (-96.5, 38.8),
        "default_zoom_9x16": 1.05,
        "default_zoom_16x9": 1.32,
    },
    "europe": {
        "file": "sat_europe_merc.jpg",
        "lon0": -28.0, "lon1": 48.0, "lat0": 28.0, "lat1": 72.0,
        "default_center": (10.5, 50.0),
        "default_zoom_9x16": 1.15,
        "default_zoom_16x9": 1.25,
    },
    "americas": {
        "file": "sat_americas_merc.jpg",
        "lon0": -168.0, "lon1": -30.0, "lat0": -56.0, "lat1": 74.0,
        "default_center": (-84.0, 14.0),
        "default_zoom_9x16": 1.05,
        "default_zoom_16x9": 1.20,
    },
    "world": {
        "file": "sat_world_merc.jpg",
        "lon0": -180.0, "lon1": 180.0, "lat0": -58.0, "lat1": 80.0,
        "default_center": (12.0, 22.0),
        "default_zoom_9x16": 1.05,
        "default_zoom_16x9": 1.05,
    },
}

# Real GPS coordinates (lon, lat) for major US states & world countries -> crisp city route animations!
ENTITY_CITIES = {
    # --- US STATES ---
    "California": [("Los Angeles", -118.24, 34.05), ("San Francisco", -122.42, 37.77)],
    "Texas": [("Houston", -95.37, 29.76), ("Dallas", -96.80, 32.78), ("Austin", -97.74, 30.27)],
    "New York": [("New York", -74.01, 40.71), ("Buffalo", -78.88, 42.89)],
    "Florida": [("Miami", -80.19, 25.76), ("Orlando", -81.38, 28.54)],
    "Illinois": [("Chicago", -87.63, 41.88)],
    "Pennsylvania": [("Philadelphia", -75.17, 39.95), ("Pittsburgh", -79.99, 40.44)],
    "Ohio": [("Columbus", -82.99, 39.96), ("Cleveland", -81.69, 41.50)],
    "Georgia": [("Atlanta", -84.39, 33.75)],
    "North Carolina": [("Charlotte", -80.84, 35.23)],
    "Michigan": [("Detroit", -83.05, 42.33)],
    "New Jersey": [("Newark", -74.17, 40.74)],
    "Virginia": [("Richmond", -77.44, 37.54)],
    "Washington": [("Seattle", -122.33, 47.61)],
    "Arizona": [("Phoenix", -112.07, 33.45)],
    "Massachusetts": [("Boston", -71.06, 42.36)],
    "Tennessee": [("Nashville", -86.78, 36.16)],
    "Indiana": [("Indianapolis", -86.16, 39.77)],
    "Missouri": [("St. Louis", -90.20, 38.63), ("Kansas City", -94.58, 39.10)],
    "Maryland": [("Baltimore", -76.61, 39.29)],
    "Wisconsin": [("Milwaukee", -87.91, 43.04)],
    "Colorado": [("Denver", -104.99, 39.74)],
    "Minnesota": [("Minneapolis", -93.27, 44.98)],
    "South Carolina": [("Charleston", -79.93, 32.78)],
    "Alabama": [("Birmingham", -86.80, 33.52)],
    "Louisiana": [("New Orleans", -90.07, 29.95)],
    "Kentucky": [("Louisville", -85.76, 38.25)],
    "Oregon": [("Portland", -122.68, 45.52)],
    "Oklahoma": [("Oklahoma City", -97.52, 35.47)],
    "Connecticut": [("Hartford", -72.68, 41.76)],
    "Utah": [("Salt Lake City", -111.89, 40.76)],
    "Iowa": [("Des Moines", -93.62, 41.59)],
    "Nevada": [("Las Vegas", -115.14, 36.17)],
    "Arkansas": [("Little Rock", -92.29, 34.75)],
    "Mississippi": [("Jackson", -90.18, 32.30)],
    "Kansas": [("Wichita", -97.34, 37.69)],
    "New Mexico": [("Albuquerque", -106.65, 35.08)],
    "Nebraska": [("Omaha", -95.93, 41.26)],
    "Idaho": [("Boise", -116.20, 43.62)],
    "West Virginia": [("Charleston", -81.63, 38.35)],
    "Maine": [("Portland", -70.26, 43.66)],
    "New Hampshire": [("Manchester", -71.45, 42.99)],
    "Rhode Island": [("Providence", -71.41, 41.82)],
    "Montana": [("Billings", -108.50, 45.78), ("Helena", -112.03, 46.59)],
    "Delaware": [("Wilmington", -75.55, 39.74)],
    "South Dakota": [("Sioux Falls", -96.73, 43.55)],
    "North Dakota": [("Fargo", -96.79, 46.88), ("Bismarck", -100.78, 46.81)],
    "Vermont": [("Burlington", -73.21, 44.48)],
    "Wyoming": [("Cheyenne", -104.82, 41.14), ("Casper", -106.31, 42.87)],
    "Alaska": [("Anchorage", -149.90, 61.22)],
    "Hawaii": [("Honolulu", -157.86, 21.31)],
    # --- WORLD & EUROPE ---
    "United States of America": [("New York", -74.01, 40.71), ("Chicago", -87.63, 41.88), ("Los Angeles", -118.24, 34.05)],
    "Canada": [("Toronto", -79.38, 43.65), ("Vancouver", -123.12, 49.28), ("Montreal", -73.57, 45.50)],
    "Mexico": [("Mexico City", -99.13, 19.43), ("Monterrey", -100.32, 25.69)],
    "Brazil": [("São Paulo", -46.63, -23.55), ("Rio", -43.17, -22.91)],
    "Argentina": [("Buenos Aires", -58.38, -34.60)],
    "France": [("Paris", 2.35, 48.86), ("Lyon", 4.83, 45.76), ("Marseille", 5.37, 43.30)],
    "United Kingdom": [("London", -0.13, 51.51), ("Manchester", -2.24, 53.48)],
    "Germany": [("Berlin", 13.40, 52.52), ("Munich", 11.58, 48.14), ("Frankfurt", 8.68, 50.11)],
    "Spain": [("Madrid", -3.70, 40.42), ("Barcelona", 2.17, 41.39)],
    "Italy": [("Rome", 12.50, 41.90), ("Milan", 9.19, 45.46)],
    "Poland": [("Warsaw", 21.01, 52.23), ("Krakow", 19.94, 50.06)],
    "Ukraine": [("Kyiv", 30.52, 50.45)],
    "Norway": [("Oslo", 10.75, 59.91), ("Bergen", 5.32, 60.39)],
    "Sweden": [("Stockholm", 18.07, 59.33)],
    "Finland": [("Helsinki", 24.94, 60.17)],
    "Switzerland": [("Zurich", 8.54, 47.37), ("Geneva", 6.14, 46.20)],
    "Netherlands": [("Amsterdam", 4.90, 52.37)],
    "Belgium": [("Brussels", 4.35, 50.85)],
    "Austria": [("Vienna", 16.37, 48.21)],
    "Greece": [("Athens", 23.73, 37.98)],
    "Portugal": [("Lisbon", -9.14, 38.72)],
    "Turkey": [("Istanbul", 28.98, 41.01), ("Ankara", 32.86, 39.93)],
    "Russia": [("Moscow", 37.62, 55.76), ("St. Petersburg", 30.34, 59.93)],
    "China": [("Beijing", 116.41, 39.90), ("Shanghai", 121.47, 31.23)],
    "Japan": [("Tokyo", 139.69, 35.69), ("Osaka", 135.50, 34.69)],
    "South Korea": [("Seoul", 126.98, 37.57)],
    "India": [("New Delhi", 77.21, 28.61), ("Mumbai", 72.88, 19.08)],
    "Australia": [("Sydney", 151.21, -33.87), ("Melbourne", 144.96, -37.81)],
    "New Zealand": [("Auckland", 174.76, -36.85)],
    "Saudi Arabia": [("Riyadh", 46.68, 24.71)],
    "Egypt": [("Cairo", 31.24, 30.04)],
    "South Africa": [("Johannesburg", 28.05, -26.20), ("Cape Town", 18.42, -33.92)],
    "Nigeria": [("Lagos", 3.38, 6.52)],
    "Algeria": [("Algiers", 3.06, 36.75)],
    "Morocco": [("Casablanca", -7.59, 33.57)],
    "Indonesia": [("Jakarta", 106.85, -6.21)],
    "Colombia": [("Bogota", -74.07, 4.71)],
    "Chile": [("Santiago", -70.67, -33.45)],
    "Peru": [("Lima", -77.04, -12.05)],
    "Venezuela": [("Caracas", -66.90, 10.48)],
    "Iceland": [("Reykjavik", -21.90, 64.15)],
    "Ireland": [("Dublin", -6.26, 53.35)],
    "Denmark": [("Copenhagen", 12.57, 55.68)],
    "Czechia": [("Prague", 14.44, 50.08)],
    "Romania": [("Bucharest", 26.10, 44.43)],
    "Hungary": [("Budapest", 19.04, 47.50)],
}

_ATLAS_CACHE = {}


def _merc_y(lat: float) -> float:
    lat = max(-85.0, min(85.0, float(lat)))
    r = math.radians(lat)
    return (1.0 - math.asinh(math.tan(r)) / math.pi) * 0.5


def _merc_x(lon: float) -> float:
    return (float(lon) + 180.0) / 360.0


class SatelliteAtlas:
    """
    Holds the real Esri World Imagery satellite RGB/BGR canvas and exact pixel-aligned
    Web Mercator polygons + centroids + city points for an arena.
    """
    def __init__(self, arena: str):
        self.arena = arena if arena in SAT_CONFIGS else "world"
        cfg = SAT_CONFIGS[self.arena]
        self.cfg = cfg

        sat_path = os.path.join(MAPS_DIR, cfg["file"])
        im = Image.open(sat_path).convert("RGB")
        # Subtle documentary Netflix/GeoMap color grade (+10% brightness, +16% color, +8% contrast!)
        im = ImageEnhance.Brightness(im).enhance(1.10)
        im = ImageEnhance.Color(im).enhance(1.16)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        self.sat_rgb = np.array(im, dtype=np.uint8)
        self.sat_bgr = cv2.cvtColor(self.sat_rgb, cv2.COLOR_RGB2BGR)
        self.H, self.W = self.sat_bgr.shape[:2]

        self.mx0 = _merc_x(cfg["lon0"])
        self.mx1 = _merc_x(cfg["lon1"])
        self.my0 = _merc_y(cfg["lat1"])
        self.my1 = _merc_y(cfg["lat0"])

        self.entities = {}   # name -> {"polys_px": [np.ndarray(N,2)], "centroid_px": (x,y), "bbox_px": (x0,y0,x1,y1)}
        self._load_polygons()

    def lonlat_to_px(self, lon: float, lat: float):
        nx = (_merc_x(lon) - self.mx0) / (self.mx1 - self.mx0)
        ny = (_merc_y(lat) - self.my0) / (self.my1 - self.my0)
        return (nx * self.W, ny * self.H)

    def _load_polygons(self):
        if self.arena == "us_states":
            path = os.path.join(MAPS_DIR, "us_states.geojson")
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for feat in data["features"]:
                name = feat["properties"]["name"]
                if name in ("Puerto Rico", "District of Columbia"):
                    continue
                geom = feat["geometry"]
                raw_polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
                polys_px = []
                for poly in raw_polys:
                    ring = poly[0]
                    pts = []
                    for lon, lat in ring:
                        if name == "Alaska" and lon > 0:
                            lon -= 360.0
                        if name == "Alaska":
                            # Clean inset on Pacific ocean bottom-left so Alaska stays visible on US map!
                            x = self.W * (0.04 + ((lon - (-172.0)) / 44.0) * 0.16)
                            y = self.H * (0.72 + ((71.5 - lat) / 18.5) * 0.21)
                        elif name == "Hawaii":
                            x = self.W * (0.21 + ((lon - (-160.5)) / 6.5) * 0.08)
                            y = self.H * (0.81 + ((22.4 - lat) / 4.0) * 0.12)
                        else:
                            x, y = self.lonlat_to_px(lon, lat)
                        pts.append([x, y])
                    if len(pts) >= 3:
                        polys_px.append(np.array(pts, dtype=np.float32))
                if polys_px:
                    self._register_entity(name, polys_px)
        else:
            path = os.path.join(MAPS_DIR, "world_110m.geojson")
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for feat in data["features"]:
                props = feat["properties"]
                name = props.get("NAME") or props.get("ADMIN") or "Unknown"
                if name == "Antarctica":
                    continue
                cont = props.get("CONTINENT", "")
                if self.arena == "europe":
                    if cont != "Europe" and name not in ("Turkey", "Cyprus"):
                        continue
                    if name == "Russia":
                        continue
                elif self.arena == "americas":
                    if cont not in ("North America", "South America"):
                        continue
                geom = feat["geometry"]
                raw_polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
                polys_px = []
                for poly in raw_polys:
                    ring = poly[0]
                    lons = [pt[0] for pt in ring]
                    if max(lons) - min(lons) > 180:
                        continue
                    pts = [list(self.lonlat_to_px(lon, lat)) for lon, lat in ring]
                    if len(pts) >= 3:
                        arr = np.array(pts, dtype=np.float32)
                        # Keep if intersects atlas bounds
                        if arr[:, 0].max() >= -20 and arr[:, 0].min() <= self.W + 20 and arr[:, 1].max() >= -20 and arr[:, 1].min() <= self.H + 20:
                            polys_px.append(arr)
                if polys_px:
                    self._register_entity(name, polys_px)

    def _register_entity(self, name, polys_px):
        # Use largest polygon for primary centroid so islands don't drag labels into the sea!
        largest = max(polys_px, key=lambda a: cv2.contourArea(a))
        M = cv2.moments(largest)
        if abs(M["m00"]) > 1e-3:
            cx, cy = M["m10"] / M["m00"], M["m01"] / M["m00"]
        else:
            cx, cy = float(largest[:, 0].mean()), float(largest[:, 1].mean())
        all_p = np.vstack(polys_px)
        bbox = (float(all_p[:, 0].min()), float(all_p[:, 1].min()),
                float(all_p[:, 0].max()), float(all_p[:, 1].max()))
        self.entities[name] = {
            "polys_px": polys_px,
            "centroid_px": (float(cx), float(cy)),
            "bbox_px": bbox,
        }

    def get_entity_city_points(self, name: str):
        """Return list of (city_name, px, py) inside this entity (real GPS or clean centroid fallback)."""
        if name in ENTITY_CITIES:
            out = []
            for cname, lon, lat in ENTITY_CITIES[name]:
                if name == "Alaska":
                    x = self.W * (0.04 + ((lon - (-172.0)) / 44.0) * 0.16)
                    y = self.H * (0.72 + ((71.5 - lat) / 18.5) * 0.21)
                elif name == "Hawaii":
                    x = self.W * (0.21 + ((lon - (-160.5)) / 6.5) * 0.08)
                    y = self.H * (0.81 + ((22.4 - lat) / 4.0) * 0.12)
                else:
                    x, y = self.lonlat_to_px(lon, lat)
                out.append((cname, float(x), float(y)))
            return out
        ent = self.entities.get(name)
        if ent:
            cx, cy = ent["centroid_px"]
            short = name.replace("United States of America", "USA").replace("United Kingdom", "UK")
            return [(short, cx, cy)]
        return []


def get_satellite_atlas(arena: str) -> SatelliteAtlas:
    key = arena if arena in SAT_CONFIGS else "world"
    if key not in _ATLAS_CACHE:
        _ATLAS_CACHE[key] = SatelliteAtlas(key)
    return _ATLAS_CACHE[key]


# =====================================================================
# DOCUMENTARY MEDIA HARVESTER (PIXABAY -> WIKIMEDIA COMMONS $0/MO!)
# =====================================================================
def _scenario_search_queries(sc: dict):
    txt = f"{sc.get('id', '')} {sc.get('title_long', '')} {sc.get('premise', '')}".lower()
    if any(k in txt for k in ("electric", "power", "grid", "blackout")):
        return ["high voltage transmission tower sky", "power plant night lights", "city skyline night aerial"]
    if any(k in txt for k in ("import", "border", "trade", "cargo", "supply")):
        return ["container ship port aerial", "freight train landscape", "highway semi trucks traffic"]
    if any(k in txt for k in ("oil", "fuel", "gas", "energy", "diesel")):
        return ["oil refinery industrial skyline", "oil tanker ship ocean", "highway traffic jam sunset"]
    if any(k in txt for k in ("ocean", "flood", "sea", "water", "rise", "coast")):
        return ["coastal city aerial ocean", "ocean storm waves coast", "flooded street water city"]
    if any(k in txt for k in ("salary", "50k", "100k", "debt", "tax", "dollar", "cost", "afford")):
        return ["american suburban neighborhood aerial", "city downtown skyscrapers skyline", "wall street new york"]
    if any(k in txt for k in ("heat", "hot", "freeze", "ice", "winter", "desert", "climate")):
        return ["winter blizzard city snow", "desert landscape aerial", "city skyline sunset"]
    if any(k in txt for k in ("internet", "cyber", "gps", "satellite")):
        return ["data center server room lights", "earth from space satellite", "city night network aerial"]
    return ["city skyline aerial", "highway interchange aerial", "industrial port aerial"]


def _is_white_bg_cutout(im: Image.Image) -> bool:
    """Reject isolated clipart/product cutouts on pure white backgrounds so Polaroids look 100% real documentary!"""
    arr = np.array(im.resize((48, 48), Image.BILINEAR), dtype=np.float32)
    border = np.concatenate([arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :]], axis=0)
    bright_ratio = float(np.mean(np.all(border > 236, axis=1)))
    return bright_ratio > 0.45


def _fetch_wikimedia_photos(query: str, count: int = 3):
    params = urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search",
        "gsrnamespace": "6", "gsrsearch": f"{query} filetype:bitmap", "gsrlimit": str(count + 8),
        "prop": "imageinfo", "iiprop": "url|size|mime", "iiurlwidth": "800",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "LastMapStandingV23/1.0 (https://github.com)"})
    imgs = []
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="replace"))
        pages = list((data.get("query", {}).get("pages") or {}).values())
        for p in pages:
            ii = (p.get("imageinfo") or [{}])[0]
            mime = ii.get("mime", "")
            w = int(ii.get("width") or 0)
            h = int(ii.get("height") or 0)
            if mime not in ("image/jpeg", "image/png") or w < 500 or h < 320:
                continue
            if w / max(1, h) > 2.5 or h / max(1, w) > 1.8:
                continue
            u = ii.get("thumburl") or ii.get("url")
            if not u:
                continue
            try:
                ir = urllib.request.Request(u, headers={"User-Agent": "LastMapStandingV23/1.0"})
                with urllib.request.urlopen(ir, timeout=12) as resp:
                    im = Image.open(io.BytesIO(resp.read())).convert("RGB")
                if _is_white_bg_cutout(im):
                    continue
                imgs.append(im)
                if len(imgs) >= count:
                    break
            except Exception:
                continue
    except Exception:
        pass
    return imgs


def _fetch_pixabay_photos(query: str, count: int = 3):
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return []
    imgs = []
    try:
        u = f"https://pixabay.com/api/?key={urllib.parse.quote(key)}&q={urllib.parse.quote(query)}&image_type=photo&orientation=horizontal&per_page={count + 3}"
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            hits = json.loads(r.read().decode()).get("hits") or []
        for h in hits:
            pu = h.get("webformatURL")
            if not pu:
                continue
            try:
                with urllib.request.urlopen(urllib.request.Request(pu, headers={"User-Agent": "Mozilla/5.0"}), timeout=10) as resp:
                    imgs.append(Image.open(io.BytesIO(resp.read())).convert("RGB"))
                if len(imgs) >= count:
                    break
            except Exception:
                continue
    except Exception:
        pass
    return imgs


def fetch_scenario_photos(sim: dict, max_photos: int = 4, vertical: bool = False):
    """
    V41 GEOCINEMA REAL-WORLD IMPACT SCENES:
      1. Generates 3 bespoke 8K FLUX.1 photorealistic disaster/impact scenes (Day 1 Shock, Day 30 Collapse,
         Day 365 Survivor) tailored specifically to this exact geopolitical scenario!
      2. Falls back to Pixabay/Wikimedia only if any slot could not be generated.
    """
    sc = sim["scenario"]
    photos = []
    try:
        import thumbnail_v40_idea1 as _v41_lms
        _sc_id = re.sub(r"[^A-Za-z0-9_-]", "", str(sc.get("id", "lms")))[:24] or "lms"
        _od = f"/tmp/v41_lms_scenes_{_sc_id}_{'9x16' if vertical else '16x9'}"
        _ai_paths = _v41_lms.generate_v41_lms_disaster_scenes(sc, _od, vertical=vertical, count=min(3, max_photos))
        for _ap in _ai_paths:
            try:
                photos.append(Image.open(_ap).convert("RGB"))
            except Exception:
                pass
    except Exception as _lms_e:
        print(f"[V41 LMS DISASTER SCENES WARN] {_lms_e}", flush=True)

    if len(photos) < max_photos:
        queries = _scenario_search_queries(sc)
        for q in queries:
            need = max_photos - len(photos)
            if need <= 0:
                break
            got = _fetch_pixabay_photos(q, min(2, need))
            if not got:
                got = _fetch_wikimedia_photos(q, min(2, need))
            photos.extend(got)
    return photos[:max_photos]


def make_polaroid_card(photo_rgb: Image.Image, target_w: int = 320, angle_deg: float = -8.0, label: str = "") -> Image.Image:
    """Create a crisp @geomapstories-style tilted white-bordered Polaroid photo card with 3D shadow."""
    pw = int(target_w)
    ph = int(round(pw * 0.68))
    # Center-crop photo cleanly to 3:2 landscape
    src_r = photo_rgb.width / max(1, photo_rgb.height)
    tgt_r = pw / float(ph)
    if src_r > tgt_r:
        nw = int(round(photo_rgb.height * tgt_r))
        x0 = (photo_rgb.width - nw) // 2
        cropped = photo_rgb.crop((x0, 0, x0 + nw, photo_rgb.height))
    else:
        nh = int(round(photo_rgb.width / tgt_r))
        y0 = (photo_rgb.height - nh) // 2
        cropped = photo_rgb.crop((0, y0, photo_rgb.width, y0 + nh))
    cropped = cropped.resize((pw, ph), Image.LANCZOS)
    cropped = ImageEnhance.Contrast(cropped).enhance(1.12)
    cropped = ImageEnhance.Color(cropped).enhance(1.14)

    border = max(10, pw // 28)
    bot_pad = border + (26 if label else 6)
    cw, ch = pw + border * 2, ph + border + bot_pad
    card = Image.new("RGBA", (cw, ch), (248, 250, 252, 255))
    card.paste(cropped.convert("RGBA"), (border, border))
    d = ImageDraw.Draw(card)
    d.rectangle((0, 0, cw - 1, ch - 1), outline=(215, 222, 232, 255), width=2)
    if label:
        f = get_font(FONT_BLACK, max(15, pw // 19))
        d.text((cw // 2, ph + border + (bot_pad // 2)), label.upper()[:24], font=f, fill=(18, 24, 38, 255), anchor="mm")

    # Add soft drop shadow before rotation
    pad = 28
    holder = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 6, pad + 10, pad + cw + 6, pad + ch + 10), radius=6, fill=(0, 0, 0, 165))
    sh = sh.filter(ImageFilter.GaussianBlur(11))
    holder.alpha_composite(sh)
    holder.alpha_composite(card, (pad, pad))
    return holder.rotate(angle_deg, resample=Image.BICUBIC, expand=True)


# =====================================================================
# NEON BLOOM SATELLITE FRAME COMPOSITOR (OPENCV HIGH-SPEED + PIL TEXT)
# =====================================================================
def compute_camera_matrix(
    atlas: SatelliteAtlas,
    out_w: int,
    out_h: int,
    focus_px: tuple,
    zoom: float,
    fit_mode: str = "cover",
    safe_margin_px: int = 0,
):
    """Return the affine matrix mapping atlas pixels to the output frame.

    ``cover`` is the original cinematic behavior used by 16:9 long-form: it
    fills the canvas and may crop the arena. ``contain`` is the mobile-overview
    behavior used only by 9:16 Shorts/Reels/TikTok: at zoom 1 the complete
    satellite arena remains visible inside the supplied phone-safe margin.
    """
    if fit_mode not in {"cover", "contain"}:
        raise ValueError(f"Unknown satellite fit_mode={fit_mode!r}")

    margin = max(0, int(safe_margin_px)) if fit_mode == "contain" else 0
    avail_w = max(1.0, float(out_w - 2 * margin))
    avail_h = max(1.0, float(out_h - 2 * margin))
    if fit_mode == "contain":
        base_scale = min(avail_w / float(atlas.W), avail_h / float(atlas.H))
    else:
        base_scale = max(out_w / float(atlas.W), out_h / float(atlas.H))
    s = base_scale * max(1.0, float(zoom))
    fx, fy = focus_px

    if fit_mode == "contain":
        # If an axis already fits, lock it to the arena midpoint. This prevents
        # a country-focused camera target from pushing part of the world off a
        # phone screen. If a deliberate zoom makes an axis larger, clamp it.
        if atlas.W * s <= avail_w + 1.0:
            fx = atlas.W * 0.5
        else:
            half_w_src = (avail_w * 0.5) / s
            fx = max(half_w_src, min(atlas.W - half_w_src, fx))
        if atlas.H * s <= avail_h + 1.0:
            fy = atlas.H * 0.5
        else:
            half_h_src = (avail_h * 0.5) / s
            fy = max(half_h_src, min(atlas.H - half_h_src, fy))
    else:
        # Original full-bleed long-form clamp — intentionally unchanged.
        half_w_src = (out_w * 0.5) / s
        half_h_src = (out_h * 0.5) / s
        fx = max(half_w_src, min(atlas.W - half_w_src, fx))
        fy = max(half_h_src, min(atlas.H - half_h_src, fy))

    tx = out_w * 0.5 - fx * s
    ty = out_h * 0.5 - fy * s
    M = np.array([[s, 0.0, tx], [0.0, s, ty]], dtype=np.float32)
    return M, s, (fx, fy)


def project_pts(pts_px: np.ndarray, M: np.ndarray) -> np.ndarray:
    s = M[0, 0]
    tx, ty = M[0, 2], M[1, 2]
    out = np.empty_like(pts_px, dtype=np.int32)
    out[:, 0] = np.rint(pts_px[:, 0] * s + tx).astype(np.int32)
    out[:, 1] = np.rint(pts_px[:, 1] * s + ty).astype(np.int32)
    return out


def project_pt(pt_px: tuple, M: np.ndarray):
    s = M[0, 0]
    return (int(round(pt_px[0] * s + M[0, 2])), int(round(pt_px[1] * s + M[1, 2])))


_VIG_CACHE = {}
_CONTAIN_BG_CACHE = {}
_STORY_HATCH_CACHE = {}


def _get_story_hatch_u8(out_w: int, out_h: int, spacing: int = 24) -> np.ndarray:
    """Return a cached diagonal hatch used by the clean satellite story style."""
    key = (out_w, out_h, spacing)
    hatch = _STORY_HATCH_CACHE.get(key)
    if hatch is None:
        hatch = np.zeros((out_h, out_w), dtype=np.uint8)
        # A restrained cartographic hatch, similar to historical map overlays.
        for x0 in range(-out_h, out_w + spacing, spacing):
            cv2.line(hatch, (x0, 0), (x0 + out_h, out_h), 255, 2, cv2.LINE_AA)
        _STORY_HATCH_CACHE[key] = hatch
    return hatch


def _get_mobile_overview_background(out_w: int, out_h: int) -> np.ndarray:
    """Cached dark broadcast backdrop for a contained satellite map on 9:16."""
    key = (out_w, out_h)
    bg = _CONTAIN_BG_CACHE.get(key)
    if bg is None:
        y = np.linspace(0.0, 1.0, out_h, dtype=np.float32)[:, None, None]
        top = np.array([28.0, 19.0, 11.0], dtype=np.float32)[None, None, :]  # BGR
        bottom = np.array([10.0, 7.0, 4.0], dtype=np.float32)[None, None, :]
        row = top * (1.0 - y) + bottom * y
        bg = np.repeat(row, out_w, axis=1).astype(np.uint8)
        # Subtle safe-area grid makes the unused portrait space feel designed,
        # not like accidental letterboxing.
        for x in range(0, out_w, max(90, out_w // 10)):
            cv2.line(bg, (x, 0), (x, out_h - 1), (34, 28, 22), 1, cv2.LINE_AA)
        for yy in range(0, out_h, max(120, out_h // 12)):
            cv2.line(bg, (0, yy), (out_w - 1, yy), (30, 24, 19), 1, cv2.LINE_AA)
        _CONTAIN_BG_CACHE[key] = bg
    return bg


def _get_vignette_u8(out_w: int, out_h: int) -> np.ndarray:
    key = (out_w, out_h)
    v = _VIG_CACHE.get(key)
    if v is None:
        yv = np.linspace(-1.0, 1.0, out_h, dtype=np.float32)[:, None]
        xv = np.linspace(-1.0, 1.0, out_w, dtype=np.float32)[None, :]
        vig = 1.0 - np.clip((xv * xv * 0.38 + yv * yv * 0.46) - 0.22, 0.0, 0.44)
        v = np.repeat(np.clip(vig * 255.0, 0, 255).astype(np.uint8)[:, :, None], 3, axis=2)
        _VIG_CACHE[key] = v
    return v


def render_satellite_map_layer(
    atlas: SatelliteAtlas,
    out_w: int,
    out_h: int,
    focus_px: tuple,
    zoom: float,
    alive_set: set,
    eliminated_set: set,
    flashing_set: set,
    winner_name: str = "",
    highlight_color_bgr=(255, 212, 0),    # Electric Neon Cyan (BGR) like @geomapstories!
    danger_color_bgr=(66, 38, 255),      # Molten Neon Crimson (BGR)
    winner_color_bgr=(38, 208, 255),     # Radiant Imperial Gold (BGR)
    mechanic: str = "collapse",
    mech_prog: float = 0.0,
    scenario: dict = None,
    vignette: bool = True,
    fit_mode: str = "cover",
    safe_margin_px: int = 0,
    visual_style: str = "neon",
):
    """
    Ultra-fast C++/SIMD OpenCV Esri Satellite renderer.

    ``visual_style='neon'`` preserves the established long-form treatment.
    ``visual_style='clean_story'`` keeps the terrain natural and uses restrained
    outlined/hatched territories for the MapLad-inspired vertical storytelling.
    ``cover`` stays full-bleed; ``contain`` keeps the complete arena visible.
    Returns (frame_bgr, M_matrix, scale).
    """
    if visual_style not in {"neon", "clean_story"}:
        raise ValueError(f"Unknown satellite visual_style={visual_style!r}")
    M, s, _clamped = compute_camera_matrix(
        atlas, out_w, out_h, focus_px, zoom,
        fit_mode=fit_mode, safe_margin_px=safe_margin_px,
    )
    if fit_mode == "contain":
        mapped = cv2.warpAffine(
            atlas.sat_bgr, M, (out_w, out_h),
            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
            borderValue=(8, 12, 20),
        )
        frame = _get_mobile_overview_background(out_w, out_h).copy()
        x0 = max(0, int(math.floor(float(M[0, 2]))))
        y0 = max(0, int(math.floor(float(M[1, 2]))))
        x1 = min(out_w, int(math.ceil(float(M[0, 2] + atlas.W * s))))
        y1 = min(out_h, int(math.ceil(float(M[1, 2] + atlas.H * s))))
        if x1 > x0 and y1 > y0:
            frame[y0:y1, x0:x1] = mapped[y0:y1, x0:x1]
            cv2.rectangle(frame, (x0, y0), (x1 - 1, y1 - 1), (220, 236, 244), 3, cv2.LINE_AA)
    else:
        frame = cv2.warpAffine(
            atlas.sat_bgr, M, (out_w, out_h),
            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE,
        )

    elim_mask = np.zeros((out_h, out_w), dtype=np.uint8)
    alive_mask = np.zeros((out_h, out_w), dtype=np.uint8)
    flash_mask = np.zeros((out_h, out_w), dtype=np.uint8)
    win_mask = np.zeros((out_h, out_w), dtype=np.uint8)

    border_polys_alive = []
    border_polys_flash = []
    border_polys_win = []
    border_polys_elim = []

    for name, edata in atlas.entities.items():
        x0, y0, x1, y1 = edata["bbox_px"]
        sx0, sy0 = x0 * s + M[0, 2], y0 * s + M[1, 2]
        sx1, sy1 = x1 * s + M[0, 2], y1 * s + M[1, 2]
        if sx1 < -30 or sx0 > out_w + 30 or sy1 < -30 or sy0 > out_h + 30:
            continue

        proj_polys = [project_pts(p, M) for p in edata["polys_px"]]
        if winner_name and name == winner_name:
            cv2.fillPoly(win_mask, proj_polys, 255)
            border_polys_win.extend(proj_polys)
        elif name in flashing_set:
            cv2.fillPoly(flash_mask, proj_polys, 255)
            border_polys_flash.extend(proj_polys)
        elif name in alive_set:
            cv2.fillPoly(alive_mask, proj_polys, 255)
            border_polys_alive.extend(proj_polys)
        elif name in eliminated_set:
            cv2.fillPoly(elim_mask, proj_polys, 255)
            border_polys_elim.extend(proj_polys)

    solid_buf = np.empty_like(frame)

    if visual_style == "clean_story":
        # Natural satellite terrain first; translucent color and diagonal hatching
        # explain state changes without burying roads, coastlines, or relief.
        def apply_story_layer(mask_u8, color_bgr, fill_alpha, border_polys,
                              border_bgr, border_w=3, hatch=False):
            if not border_polys:
                return
            solid_buf[:, :] = color_bgr
            blended = cv2.addWeighted(frame, 1.0 - fill_alpha, solid_buf, fill_alpha, 0)
            cv2.copyTo(blended, mask_u8, frame)
            if hatch:
                hatch_mask = cv2.bitwise_and(mask_u8, _get_story_hatch_u8(out_w, out_h))
                stripe = cv2.addWeighted(frame, 0.28, solid_buf, 0.72, 0)
                cv2.copyTo(stripe, hatch_mask, frame)
            # Dark keyline plus a bright cartographic core stays crisp on phones.
            cv2.polylines(frame, border_polys, True, (8, 12, 18), border_w + 4, cv2.LINE_AA)
            cv2.polylines(frame, border_polys, True, border_bgr, border_w, cv2.LINE_AA)

        apply_story_layer(elim_mask, (54, 58, 156), 0.18, border_polys_elim,
                          (205, 214, 242), border_w=1, hatch=True)
        apply_story_layer(alive_mask, (80, 168, 214), 0.08, border_polys_alive,
                          (242, 246, 250), border_w=2, hatch=False)
        apply_story_layer(flash_mask, danger_color_bgr, 0.34, border_polys_flash,
                          (244, 247, 255), border_w=4, hatch=True)
        apply_story_layer(win_mask, winner_color_bgr, 0.30, border_polys_win,
                          (92, 238, 255), border_w=4, hatch=True)
    else:
        # Established long-form neon treatment remains unchanged.
        if border_polys_elim:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            dark_gray = cv2.convertScaleAbs(gray, alpha=0.28)
            dark_bgr = cv2.merge([dark_gray, dark_gray, dark_gray])
            blended = cv2.addWeighted(frame, 0.34, dark_bgr, 0.66, 0)
            cv2.copyTo(blended, elim_mask, frame)
            cv2.polylines(frame, border_polys_elim, True, (42, 46, 54), 1, cv2.LINE_AA)

        # Pure OpenCV C++ SIMD multi-pass neon bloom.
        sw, sh = max(16, out_w // 4), max(16, out_h // 4)

        def apply_neon_layer_fast(mask_u8, color_bgr, fill_alpha, glow_strength, border_polys, border_bgr, border_w=2):
            if not border_polys:
                return
            small = cv2.resize(mask_u8, (sw, sh), interpolation=cv2.INTER_AREA)
            blur = cv2.GaussianBlur(small, (0, 0), sigmaX=7.0, sigmaY=7.0)
            b_small = cv2.merge([
                cv2.convertScaleAbs(blur, alpha=(color_bgr[0] / 255.0) * glow_strength),
                cv2.convertScaleAbs(blur, alpha=(color_bgr[1] / 255.0) * glow_strength),
                cv2.convertScaleAbs(blur, alpha=(color_bgr[2] / 255.0) * glow_strength),
            ])
            bloom_u8 = cv2.resize(b_small, (out_w, out_h), interpolation=cv2.INTER_LINEAR)
            cv2.add(frame, bloom_u8, dst=frame)
            solid_buf[:, :] = color_bgr
            blended = cv2.addWeighted(frame, 1.0 - fill_alpha, solid_buf, fill_alpha, 0)
            cv2.copyTo(blended, mask_u8, frame)
            cv2.polylines(frame, border_polys, True, border_bgr, border_w, cv2.LINE_AA)

        apply_neon_layer_fast(alive_mask, highlight_color_bgr, fill_alpha=0.46, glow_strength=0.48,
                              border_polys=border_polys_alive, border_bgr=(255, 248, 220), border_w=2)
        apply_neon_layer_fast(flash_mask, danger_color_bgr, fill_alpha=0.62, glow_strength=0.72,
                              border_polys=border_polys_flash, border_bgr=(210, 225, 255), border_w=3)
        apply_neon_layer_fast(win_mask, winner_color_bgr, fill_alpha=0.58, glow_strength=0.82,
                              border_polys=border_polys_win, border_bgr=(230, 252, 255), border_w=3)

    # 4) Mechanic-specific glowing visual FX right over the satellite world!
    if mechanic == "laser_line" and mech_prog > 0.01:
        ang = math.radians(float((scenario or {}).get("line_angle_deg", 32)))
        dx, dy = math.cos(ang), math.sin(ang)
        nx, ny = -dy, dx
        cx0, cy0 = out_w * 0.5, out_h * 0.5
        span = math.hypot(out_w, out_h) * 0.56
        off = -span + mech_prog * (2.0 * span)
        px, py = cx0 + nx * off, cy0 + ny * off
        p1 = (int(px - dx * 2200), int(py - dy * 2200))
        p2 = (int(px + dx * 2200), int(py + dy * 2200))
        ov = frame.copy()
        cv2.line(ov, p1, p2, (40, 28, 255), 26, cv2.LINE_AA)
        cv2.addWeighted(frame, 0.72, ov, 0.28, 0, dst=frame)
        cv2.line(frame, p1, p2, (70, 50, 255), 10, cv2.LINE_AA)
        cv2.line(frame, p1, p2, (240, 245, 255), 3, cv2.LINE_AA)
    elif mechanic == "shrinking_zone" and mech_prog > 0.01:
        zc = (scenario or {}).get("zone_center", [0.46, 0.42])
        zx, zy = project_pt((zc[0] * atlas.W, zc[1] * atlas.H), M)
        r_max = int(min(out_w, out_h) * 0.58)
        r_cur = max(24, int(r_max * (1.0 - 0.86 * mech_prog)))
        zm = np.full((out_h, out_w), 255, dtype=np.uint8)
        cv2.circle(zm, (zx, zy), r_cur, 0, -1)
        solid_buf[:, :] = (25, 18, 95)
        tinted = cv2.addWeighted(frame, 0.65, solid_buf, 0.35, 0)
        cv2.copyTo(tinted, zm, frame)
        cv2.circle(frame, (zx, zy), r_cur + 5, (255, 215, 0), 4, cv2.LINE_AA)
        cv2.circle(frame, (zx, zy), r_cur, (255, 255, 255), 2, cv2.LINE_AA)

    # 5) Cached C++ uint8 Vignette (zero per-frame meshgrid / float32!)
    if vignette:
        cv2.multiply(frame, _get_vignette_u8(out_w, out_h), dst=frame, scale=1.0 / 255.0)

    return frame, M, s


# =====================================================================
# ANIMATED DOTTED CITY ROUTES + BEACON PINS + VECTOR ICONS (PIL RGBA)
# =====================================================================
def draw_city_routes_and_pins(draw: ImageDraw.ImageDraw, city_screen_pts: list, progress: float = 1.0,
                              pin_color=(255, 224, 27, 255), pulse_t: float = 0.0):
    """
    Draws @geomapstories-style curved animated white dashed arcs connecting real cities
    + glowing pulsing pins + 3D dark-stroked crisp white city labels!
    city_screen_pts: list of (label, sx, sy)
    """
    if not city_screen_pts:
        return

    # 1) Curved animated dotted route arcs between consecutive cities
    n_segs = len(city_screen_pts) - 1
    if n_segs >= 1:
        for i in range(n_segs):
            seg_p = max(0.0, min(1.0, progress * n_segs - i))
            if seg_p <= 0.02:
                continue
            _, x1, y1 = city_screen_pts[i]
            _, x2, y2 = city_screen_pts[i + 1]
            # Subtle arc curvature perpendicular to line
            mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
            dx, dy = x2 - x1, y2 - y1
            dist = max(1.0, math.hypot(dx, dy))
            bend = min(75.0, dist * 0.18) * (1 if i % 2 == 0 else -1)
            cx = mx - (dy / dist) * bend
            cy = my + (dx / dist) * bend

            steps = max(14, int(dist / 12))
            max_k = int(steps * seg_p)
            for k in range(0, max_k, 2):
                t0 = k / float(steps)
                t1 = min(1.0, (k + 1.1) / float(steps))
                px0 = (1 - t0) ** 2 * x1 + 2 * (1 - t0) * t0 * cx + t0 ** 2 * x2
                py0 = (1 - t0) ** 2 * y1 + 2 * (1 - t0) * t0 * cy + t0 ** 2 * y2
                px1 = (1 - t1) ** 2 * x1 + 2 * (1 - t1) * t1 * cx + t1 ** 2 * x2
                py1 = (1 - t1) ** 2 * y1 + 2 * (1 - t1) * t1 * cy + t1 ** 2 * y2
                draw.line([(px0, py0), (px1, py1)], fill=(12, 18, 30, 175), width=7)
                draw.line([(px0, py0), (px1, py1)], fill=(255, 255, 255, 245), width=4)

    # 2) Glowing pins + crisp 3D-stroked city names (with 155px collision guard -> ZERO overlapping text!)
    f_city = get_font(FONT_BLACK, 30)
    placed_labels = []
    for idx, (label, sx, sy) in enumerate(city_screen_pts):
        if idx > 0 and progress * max(1, n_segs) < idx - 0.15:
            continue
        pulse = 1.0 + 0.35 * abs(math.sin(pulse_t * 5.0 + idx))
        pr = int(14 * pulse)
        draw.ellipse((sx - pr, sy - pr, sx + pr, sy + pr), outline=pin_color, width=3)
        draw.ellipse((sx - 8, sy - 8, sx + 8, sy + 8), fill=(11, 15, 25, 255))
        draw.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), fill=pin_color)
        too_close = any(abs(sx - lx) < 165 and abs(sy - ly) < 46 for lx, ly in placed_labels)
        if not too_close:
            draw.text((sx, sy - 24), label, font=f_city, fill=(255, 255, 255, 255),
                      stroke_width=6, stroke_fill=(10, 14, 24, 245), anchor="mb")
            placed_labels.append((sx, sy))


def draw_giant_stat_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, big_num: str,
                          sub_label: str, accent=(255, 214, 18, 255), scale: float = 1.0):
    """Draws a punchy @geomapstories-style giant glowing numeric callout over the satellite map."""
    f_num = get_font(FONT_BLACK, max(36, int(112 * scale)))
    f_sub = get_font(FONT_BLACK, max(18, int(30 * scale)))
    # Heavy 3D comic/documentary shadow
    draw.text((cx, cy + 8), big_num, font=f_num, fill=(8, 12, 22, 195),
              stroke_width=14, stroke_fill=(8, 12, 22, 195), anchor="mm")
    draw.text((cx, cy), big_num, font=f_num, fill=accent,
              stroke_width=12, stroke_fill=(10, 15, 26, 255), anchor="mm")
    if sub_label:
        sb = draw.textbbox((0, 0), sub_label, font=f_sub)
        sw = sb[2] - sb[0] + 44
        sy = cy + int(70 * scale)
        draw.rounded_rectangle((cx - sw // 2, sy - 22, cx + sw // 2, sy + 22), radius=22,
                               fill=(11, 16, 28, 225), outline=accent, width=3)
        draw.text((cx, sy), sub_label, font=f_sub, fill=(255, 255, 255, 255), anchor="mm")


def draw_floating_cinema_captions(draw: ImageDraw.ImageDraw, words: list, t: float,
                                  cx: int, cy: int, max_width: int = 940,
                                  font_size: int = 58, hot_words: set = None):
    """SUPERNOVA captions: readable English phrases, white type, restrained amber emphasis, no box."""
    if not words:
        return
    active_idx = -1
    for i, w in enumerate(words):
        if w["start"] - 0.03 <= t <= w["end"] + 0.15:
            active_idx = i
            break
    if active_idx < 0:
        return

    # Long-form gets a natural phrase; vertical reels stay brisk and compact.
    chunk_n = 7 if max_width >= 1200 else 3
    chunk_start = (active_idx // chunk_n) * chunk_n
    chunk = words[chunk_start:min(len(words), chunk_start + chunk_n)]
    toks = [str(w["word"]).strip().upper() for w in chunk]
    hot = hot_words or {"SURVIVES", "COLLAPSES", "LAST", "ONLY", "WINNER", "FINAL", "OFFLINE"}

    # Balance into at most two lines for the approved full-screen subtitle treatment.
    lines = [list(range(len(toks)))]
    if chunk_n > 3 and len(toks) > 4:
        total_chars = sum(len(x) for x in toks) + len(toks) - 1
        best_cut, best_diff = len(toks) // 2, 10**9
        for cut in range(2, len(toks) - 1):
            left = sum(len(x) for x in toks[:cut]) + cut - 1
            diff = abs(total_chars - 2 * left)
            if diff < best_diff:
                best_cut, best_diff = cut, diff
        lines = [list(range(best_cut)), list(range(best_cut, len(toks)))]

    f = get_font(FONT_BLACK, font_size)
    max_line = max(draw.textlength(" ".join(toks[i] for i in line), font=f) for line in lines)
    if max_line > max_width:
        f = get_font(FONT_BLACK, max(32, int(font_size * max_width / max_line)))
    line_h = int(getattr(f, "size", font_size) * 1.22)
    start_y = cy - line_h * (len(lines) - 1)
    sp_w = draw.textlength(" ", font=f)
    for row, line in enumerate(lines):
        widths = [draw.textlength(toks[i], font=f) for i in line]
        total_w = sum(widths) + sp_w * max(0, len(line) - 1)
        cur_x = cx - total_w * 0.5
        yy = start_y + row * line_h
        for i, tw in zip(line, widths):
            clean = "".join(c for c in toks[i] if c.isalnum())
            is_spoken = (chunk_start + i) == active_idx
            col = (246, 191, 58, 255) if (is_spoken or clean in hot) else (248, 249, 250, 255)
            draw.text((cur_x, yy + 4), toks[i], font=f, fill=(0, 0, 0, 185),
                      stroke_width=9, stroke_fill=(0, 0, 0, 185), anchor="lm")
            draw.text((cur_x, yy), toks[i], font=f, fill=col,
                      stroke_width=4, stroke_fill=(3, 6, 10, 245), anchor="lm")
            cur_x += tw + sp_w

def render_broll_cutaway_frame(photo_rgb: Image.Image, out_w: int, out_h: int,
                               u: float, ticker_label: str = "REAL-WORLD IMPACT") -> Image.Image:
    """
    Renders a crisp documentary B-Roll cutaway frame (2.2s smooth Ken-Burns zoom + subtle handheld sway
    + broadcast vignette + subtle top-left live ticker pill) just like @geomapstories!
    """
    zoom = 1.06 + 0.14 * u
    # Cover-resize photo to zoomed target
    src_r = photo_rgb.width / max(1, photo_rgb.height)
    tgt_r = out_w / float(out_h)
    if src_r > tgt_r:
        nh = int(round(out_h * zoom))
        nw = int(round(nh * src_r))
    else:
        nw = int(round(out_w * zoom))
        nh = int(round(nw / src_r))
    scaled = photo_rgb.resize((nw, nh), Image.LANCZOS)
    sway_x = int(math.sin(u * math.pi * 2.2) * 14)
    sway_y = int(math.cos(u * math.pi * 1.5) * 8)
    x0 = max(0, min(nw - out_w, (nw - out_w) // 2 + sway_x))
    y0 = max(0, min(nh - out_h, (nh - out_h) // 2 + sway_y))
    bg = scaled.crop((x0, y0, x0 + out_w, y0 + out_h))
    bg = ImageEnhance.Contrast(bg).enhance(1.14)
    bg = ImageEnhance.Color(bg).enhance(1.08)

    # Broadcast vignette + subtle dark gradient top/bottom for caption legibility
    arr = np.array(bg, dtype=np.float32)
    yv = np.linspace(-1.0, 1.0, out_h, dtype=np.float32)[:, None]
    xv = np.linspace(-1.0, 1.0, out_w, dtype=np.float32)[None, :]
    vig = 1.0 - np.clip((xv * xv * 0.35 + yv * yv * 0.55) - 0.18, 0.0, 0.50)
    arr = np.clip(arr * vig[:, :, None], 0, 255).astype(np.uint8)
    img = Image.fromarray(arr).convert("RGBA")

    # Sleek red-dot documentary badge
    d = ImageDraw.Draw(img)
    f_t = get_font(FONT_BLACK, 24)
    tb = d.textbbox((0, 0), ticker_label, font=f_t)
    tw = tb[2] - tb[0] + 58
    tx0, ty0 = 42, 130 if out_h > out_w else 36
    d.rounded_rectangle((tx0, ty0, tx0 + tw, ty0 + 48), radius=24, fill=(10, 15, 26, 215), outline=(255, 58, 76, 255), width=3)
    d.ellipse((tx0 + 16, ty0 + 16, tx0 + 32, ty0 + 32), fill=(255, 48, 66, 255))
    d.text((tx0 + 44, ty0 + 24), ticker_label, font=f_t, fill=(255, 255, 255, 255), anchor="lm")
    return img
