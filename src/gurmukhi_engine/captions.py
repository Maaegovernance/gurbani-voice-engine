"""Caption overlays — the proven Pauri 12 method.

Each caption is a full-frame 1080x1920 transparent PNG: a dark
translucent panel in the lower third (inside the 9:16 safe zone),
the Gurmukhi line in GOLD (Noto Sans Gurmukhi), the English
translation beneath it (DejaVu Sans). The renderer composites each
PNG over its segment window, so captions are permanently embedded
and synchronised — Production Standard point 4.

The Gurmukhi drawn here is the corpus-exact display text (drishya),
including the ॥ verse marker where the corpus carries it. Captions
are never respelled for any engine's convenience.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1920
GOLD = (255, 199, 64, 255)
WHITE = (255, 255, 255, 255)
PANEL = (0, 0, 0, 150)
PANEL_Y0, PANEL_Y1 = 1400, 1780
GURMUKHI_SIZE = 62
ENGLISH_SIZE = 38


def _font(family: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        out = subprocess.run(["fc-match", "-f", "%{file}", family],
                             capture_output=True, text=True, timeout=10)
        path = out.stdout.strip()
        if path:
            return ImageFont.truetype(path, size)
    except Exception:
        pass
    raise RuntimeError(f"font not found via fc-match: {family}")


def render_caption(gurmukhi: str, english: str, out_path: Path,
                   gurmukhi_font: str = "Noto Sans Gurmukhi",
                   english_font: str = "DejaVu Sans") -> Path:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([50, PANEL_Y0, WIDTH - 50, PANEL_Y1], radius=28,
                        fill=PANEL)
    gf = _font(gurmukhi_font, GURMUKHI_SIZE)
    ef = _font(english_font, ENGLISH_SIZE)

    def centred(text: str, font, y: int, fill) -> None:
        w = d.textlength(text, font=font)
        d.text(((WIDTH - w) / 2, y), text, font=font, fill=fill)

    centred(gurmukhi, gf, PANEL_Y0 + 55, GOLD)
    if english:
        # English may be long; shrink to fit one line inside the panel
        size = ENGLISH_SIZE
        while d.textlength(english, font=ef) > WIDTH - 160 and size > 20:
            size -= 2
            ef = _font(english_font, size)
        centred(english, ef, PANEL_Y0 + 185, WHITE)
    out_path = Path(out_path)
    img.save(out_path)
    return out_path
