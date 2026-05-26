#!/usr/bin/env python3
"""Generate neon/cyberpunk app icons for the CrossFit Clock PWA."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import os, math

OUT = os.path.dirname(os.path.abspath(__file__))

CYAN    = (0, 240, 255, 255)
MAGENTA = (255, 43, 214, 255)
BG_TOP  = (10, 10, 16, 255)
BG_BOT  = (0, 0, 0, 255)

def make_icon(size, rounded=True):
    # Render at 4x for supersampling, then downscale
    s = size * 4
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Background — vertical gradient
    bg = Image.new('RGBA', (s, s), BG_BOT)
    bgd = ImageDraw.Draw(bg)
    for y in range(s):
        t = y / s
        r = int(BG_TOP[0] * (1 - t) + BG_BOT[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOT[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOT[2] * t)
        bgd.line([(0, y), (s, y)], fill=(r, g, b, 255))

    # Rounded square mask
    mask = Image.new('L', (s, s), 0)
    md = ImageDraw.Draw(mask)
    radius = int(s * 0.225)
    md.rounded_rectangle([0, 0, s, s], radius=radius, fill=255)
    img.paste(bg, (0, 0), mask)

    # Glowing ring layer
    ring = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    cx, cy = s // 2, s // 2
    radius_outer = int(s * 0.34)
    stroke = int(s * 0.055)
    # Almost-full arc, gap at top center
    rd.arc(
        [cx - radius_outer, cy - radius_outer, cx + radius_outer, cy + radius_outer],
        start=-70, end=250, fill=CYAN, width=stroke,
    )
    # Glow — blur a copy and composite under
    glow = ring.filter(ImageFilter.GaussianBlur(radius=int(s * 0.025)))
    img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, glow)  # double for intensity
    img = Image.alpha_composite(img, ring)

    # Magenta tick at the "12" gap
    tick = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    td = ImageDraw.Draw(tick)
    tick_r = int(s * 0.045)
    td.ellipse(
        [cx - tick_r, cy - radius_outer - tick_r,
         cx + tick_r, cy - radius_outer + tick_r],
        fill=MAGENTA,
    )
    tick_glow = tick.filter(ImageFilter.GaussianBlur(radius=int(s * 0.02)))
    img = Image.alpha_composite(img, tick_glow)
    img = Image.alpha_composite(img, tick)

    # Center digits "00"
    # Use a system font; fall back gracefully
    font = None
    for path in [
        "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Monaco.ttf",
    ]:
        try:
            font = ImageFont.truetype(path, int(s * 0.32))
            break
        except OSError:
            continue
    if font:
        text = "00"
        text_layer = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        td2 = ImageDraw.Draw(text_layer)
        bbox = td2.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (s - tw) // 2 - bbox[0]
        ty = (s - th) // 2 - bbox[1] - int(s * 0.01)
        td2.text((tx, ty), text, font=font, fill=CYAN)
        text_glow = text_layer.filter(ImageFilter.GaussianBlur(radius=int(s * 0.018)))
        img = Image.alpha_composite(img, text_glow)
        img = Image.alpha_composite(img, text_layer)

    # Re-apply the rounded mask so glow doesn't bleed outside corners
    final = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    final.paste(img, (0, 0), mask)

    # Downscale with lanczos
    out = final.resize((size, size), Image.LANCZOS)
    return out

# Apple touch icon should be opaque (iOS will round corners for it).
def make_apple_touch(size):
    img = make_icon(size)
    # iOS expects opaque
    opaque = Image.new('RGB', (size, size), (0, 0, 0))
    opaque.paste(img, (0, 0), img)
    return opaque

sizes = [
    ("icon-192.png", 192, False),
    ("icon-512.png", 512, False),
    ("apple-touch-icon.png", 180, True),
    ("favicon-32.png", 32, False),
    ("favicon-16.png", 16, False),
]

for name, size, apple in sizes:
    out = make_apple_touch(size) if apple else make_icon(size)
    out.save(os.path.join(OUT, name))
    print(f"  {name} ({size}x{size})")

print("done")
