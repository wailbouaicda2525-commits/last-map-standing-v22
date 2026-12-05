"""
make_dog_brand_assets.py — Generate FACTS ABOUT DOGS brand kit (no external images).

Outputs (brand/dog/):
  Woof-Avatar-1080x1080.png        channel avatar ("woof!" badge + paw, like the cat logo)
  Woof-Banner-2560x1440.png        channel banner (safe-area centered text)
  Woof-Watermark-150x150.png       transparent video watermark (paw)

Run:  python3 brand/make_dog_brand_assets.py
Fonts: repo fonts/ (Anton / Montserrat Black / JetBrains Mono).
"""
import os

from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "brand", "dog")
FONTS = os.path.join(BASE, "fonts")
os.makedirs(OUT, exist_ok=True)

RED = (226, 20, 44)          # meow-badge red
RED_DARK = (178, 10, 32)
TEAL = (0, 191, 166)
CREAM = (248, 244, 236)
INK = (14, 16, 22)
AMBER = (246, 191, 58)


def font(name: str, size: int):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def draw_paw(d: ImageDraw.ImageDraw, cx: int, cy: int, s: int, fill) -> None:
    d.ellipse((cx - s // 2, cy - s // 4, cx + s // 2, cy + s // 2), fill=fill)
    for dx, dy in ((-s, -s // 2), (-s // 3, -s), (s // 3, -s), (s, -s // 2)):
        r = max(4, s // 3)
        d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=fill)


def woof_badge(size_w: int, size_h: int, tilt: bool = True) -> Image.Image:
    """Red rounded badge with lowercase 'woof!' — the dog twin of the 'meow' logo."""
    pad = int(size_h * 0.35)
    layer = Image.new("RGBA", (size_w + pad * 2, size_h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = pad, pad, pad + size_w, pad + size_h
    # drop shadow
    d.rounded_rectangle((x0 + 10, y0 + 16, x1 + 10, y1 + 16), radius=size_h // 3, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, y0, x1, y1), radius=size_h // 3, fill=(*RED, 255), outline=(*RED_DARK, 255), width=max(4, size_h // 40))
    f = font("Montserrat-Black.ttf", int(size_h * 0.62))
    txt = "woof!"
    tw = d.textlength(txt, font=f)
    d.text(((layer.width - tw) / 2, y0 + size_h * 0.13), txt, font=f, fill=(255, 255, 255, 255))
    if tilt:
        layer = layer.rotate(-4, resample=Image.Resampling.BICUBIC, expand=True)
    return layer


def make_avatar() -> str:
    S = 1080
    im = Image.new("RGB", (S, S), (16, 20, 28))
    d = ImageDraw.Draw(im, "RGBA")
    # warm radial-ish backdrop: concentric soft circles
    for r in range(720, 200, -60):
        shade = 26 + (720 - r) // 12
        d.ellipse((S // 2 - r, S // 2 - r, S // 2 + r, S // 2 + r), fill=(shade, shade + 4, shade + 10))
    # paw trail
    for k, (px, py, s) in enumerate([(210, 760, 40), (330, 830, 34), (740, 250, 44), (850, 330, 36), (800, 800, 38)]):
        draw_paw(d, px, py, s, (*TEAL, 200))
    # big paw above badge
    draw_paw(d, S // 2, 300, 110, (*AMBER, 255))
    # ears: two dark rounded shapes flanking the badge (dog hint)
    d.rounded_rectangle((120, 470, 250, 760), radius=65, fill=(46, 32, 22, 255))
    d.rounded_rectangle((830, 470, 960, 760), radius=65, fill=(46, 32, 22, 255))
    badge = woof_badge(640, 250)
    im.paste(badge, ((S - badge.width) // 2, 400), badge)
    d = ImageDraw.Draw(im)
    f = font("JetBrainsMono-Bold.ttf", 44)
    txt = "FACTS ABOUT DOGS"
    tw = d.textlength(txt, font=f)
    d.text(((S - tw) / 2, 815), txt, font=f, fill=CREAM)
    f2 = font("Montserrat-Bold.ttf", 40)
    txt2 = "DOG BREED 101"
    tw2 = d.textlength(txt2, font=f2)
    d.text(((S - tw2) / 2, 883), txt2, font=f2, fill=TEAL)
    out = os.path.join(OUT, "Woof-Avatar-1080x1080.png")
    im.save(out, "PNG")
    return out


def make_banner() -> str:
    W, H = 2560, 1440
    im = Image.new("RGB", (W, H), (13, 22, 30))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 160):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 8), width=2)
    for y in range(0, H, 160):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 8), width=2)
    # paw scatter (edges only; keep safe area clean)
    paws = [(180, 220, 46), (330, 330, 34), (2380, 260, 46), (2240, 390, 34),
            (220, 1180, 40), (2400, 1150, 42), (420, 1080, 28), (2150, 1080, 28)]
    for px, py, s in paws:
        draw_paw(d, px, py, s, (*TEAL, 110))
    # safe area guide: center 1236x338-ish (YouTube template center) — text centered there
    cx = W // 2
    badge = woof_badge(460, 170)
    im.paste(badge, (cx - badge.width // 2, 215), badge)
    d = ImageDraw.Draw(im, "RGBA")
    f_small = font("JetBrainsMono-Bold.ttf", 44)
    txt = "NEW VIDEO EVERY DAY  •  BREED 101 GUIDES"
    tw = d.textlength(txt, font=f_small)
    d.text((cx - tw / 2, 560), txt, font=f_small, fill=TEAL)
    f_big = font("Anton-Regular.ttf", 162)
    txt2 = "FACTS ABOUT DOGS"
    tw2 = d.textlength(txt2, font=f_big)
    d.text((cx - tw2 / 2, 640), txt2, font=f_big, fill=CREAM)
    f_sub = font("Montserrat-Bold.ttf", 46)
    txt3 = "Watch BEFORE You Buy — Temperament, Health & Real Cost"
    tw3 = d.textlength(txt3, font=f_sub)
    d.text((cx - tw3 / 2, 880), txt3, font=f_sub, fill=(200, 208, 220, 255))
    out = os.path.join(OUT, "Woof-Banner-2560x1440.png")
    im.save(out, "PNG")
    return out


def make_watermark() -> str:
    S = 150
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_paw(d, S // 2, S // 2 + 8, 34, (255, 255, 255, 235))
    out = os.path.join(OUT, "Woof-Watermark-150x150.png")
    im.save(out, "PNG")
    return out


if __name__ == "__main__":
    for p in (make_avatar(), make_banner(), make_watermark()):
        print(f"[WOOF BRAND] {p} ({os.path.getsize(p) / 1024:.0f} KB)")
