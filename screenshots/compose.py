"""Compose Play Store screenshots: bold headline top-center, app screenshot below."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = Path(sys.argv[1])
OUT = SRC / "play-store"
OUT.mkdir(exist_ok=True)

W, H = 1080, 2160  # 1:2, within Play's limit (long side <= 2x short side)
STATUS_BAR = 140   # px at 1440-wide capture
FONT = ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", 92, index=0)  # Bold
TOP, BOTTOM = (10, 102, 216), (6, 58, 140)  # app primary -> deeper blue

SHOTS = [
    ("07-save-from-share.png", "Save links from\nany app"),
    ("01-home.png", "All your links\nin one place"),
    ("02-tag-filter.png", "Auto-tagged\nfor you"),
    ("05-folders.png", "Organize with\nfolders"),
    ("09-folder-picker.png", "File links in\none tap"),
    ("03-search.png", "Find any link\ninstantly"),
    ("04-edit-link.png", "Edit titles, tags\nand more"),
    ("06-folder-detail.png", "Your collections,\nyour way"),
]


def background():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    return bg


def rounded(img, r):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *img.size], r, fill=255)
    img.putalpha(mask)
    return img


for i, (name, caption) in enumerate(SHOTS, 1):
    shot = Image.open(SRC / name).convert("RGB")
    shot = shot.crop((0, STATUS_BAR, shot.width, shot.height))

    canvas = background()
    d = ImageDraw.Draw(canvas)
    d.multiline_text((W // 2, 100), caption, font=FONT, fill="white", anchor="ma", align="center", spacing=14)

    # Phone: screenshot inside a dark bezel, bleeding off the bottom edge
    pw = 800
    ph = round(shot.height * pw / shot.width)
    screen = rounded(shot.resize((pw, ph), Image.LANCZOS), 48)
    bezel = 16
    phone = Image.new("RGBA", (pw + 2 * bezel, ph + 2 * bezel), (0, 0, 0, 0))
    ImageDraw.Draw(phone).rounded_rectangle([0, 0, *phone.size], 48 + bezel, fill=(17, 20, 26, 255))
    phone.alpha_composite(screen, (bezel, bezel))

    x, y = (W - phone.width) // 2, 420
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x, y + 24, x + phone.width, y + phone.height + 24], 64, fill=(0, 0, 0, 110)
    )
    canvas = canvas.convert("RGBA")
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(36)))
    canvas.alpha_composite(phone, (x, y))
    canvas.convert("RGB").save(OUT / f"{i:02d}-{name.split('-', 1)[1]}", optimize=True)

print("wrote", len(SHOTS), "to", OUT)
