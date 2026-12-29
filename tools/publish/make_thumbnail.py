"""Brand thumbnails and Shorts/Reels covers from a small JSON spec.

    studio thumbnail publish/thumbnails.json          # renders every entry + contact_sheet.jpg

Spec (paths relative to the JSON file):
{
  "theme": "night" | "slate" | "saffron",
  "thumbnails": [
    {
      "out": "thumbnails/long_A.jpg",
      "format": "long" | "short",                 # 1280x720 | 1080x1920 (Shorts + Reels cover)
      "background": "../media/moon.jpg",   # optional; brand gradient if omitted
      "focus": [0.5, 0.4],                        # optional crop centre of the background (0-1)
      "subject": "../media/astronaut.png",          # optional RGBA cut-out, placed opposite the text
      "kicker": "APOLLO 11",               # optional small label above the headline
      "headline": "17 SECONDS OF *FUEL*",          # *words* render in the accent colour
      "accent": "gold" | "red" | "green" | "saffron" | "blue",
      "text_side": "left" | "right" | "center" | "bottom",   # long format only ("bottom" keeps faces clear); shorts are always centred
      "headline_style": "impact" | "serif",       # condensed sans (default) or the title serif
      "badge": "PART 1"                            # optional corner tag
    }
  ]
}
"""
import json
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

FONTS_DIR = Path(__file__).resolve().parents[2] / "fonts"
CANVAS_SIZES = {"long": (1280, 720), "short": (1080, 1920)}
# Shorts/Reels UI covers the top ~12% and bottom ~22%; Instagram's grid shows the middle 3:4.
SHORT_SAFE_BOX = (90, 330, 990, 1440)
MAX_JPEG_BYTES = 2_000_000


@dataclass(frozen=True)
class ChannelTheme:
    background: str
    ink: str
    accents: dict
    impact_font: tuple
    serif_font: tuple
    label_font: tuple
    gold_frame: bool


THEMES = {
    "night": ChannelTheme(
        background="#070D1A", ink="#F8FAFC",
        accents={"gold": "#FBBF24", "red": "#EF4444", "green": "#22C55E", "saffron": "#F59E0B", "blue": "#38BDF8"},
        impact_font=("Anton-Regular.ttf", None), serif_font=("PlayfairDisplay-Variable.ttf", 900),
        label_font=("Inter-Variable.ttf", 800), gold_frame=False),
    "slate": ChannelTheme(
        background="#0B0E14", ink="#F5F1E6",
        accents={"gold": "#D4AF37", "red": "#E0453A", "green": "#34A56F", "saffron": "#E07A1F", "blue": "#5B9BD5"},
        impact_font=("Anton-Regular.ttf", None), serif_font=("PlayfairDisplay-Variable.ttf", 900),
        label_font=("Inter-Variable.ttf", 800), gold_frame=True),
    "saffron": ChannelTheme(
        background="#120E1F", ink="#F3E9D2",
        accents={"gold": "#C9A227", "saffron": "#E07A1F", "red": "#C2362F", "green": "#3F9B6B", "blue": "#5B84B1"},
        impact_font=("Oswald-Variable.ttf", 700), serif_font=("Cinzel-Variable.ttf", 900),
        label_font=("Inter-Variable.ttf", 800), gold_frame=False),
}
FALLBACK_FONT = ("Inter-Variable.ttf", 900)


@lru_cache(maxsize=None)
def glyph_coverage(font_file: str) -> frozenset:
    return frozenset(TTFont(FONTS_DIR / font_file).getBestCmap())


@lru_cache(maxsize=None)
def load_font(font_file: str, weight, size: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONTS_DIR / font_file), size)
    if weight is not None:
        axes = font.get_variation_axes()
        font.set_variation_by_axes([weight if axis["name"] in (b"Weight", "Weight") else axis["default"] for axis in axes])
    return font


def hex_rgb(colour: str) -> tuple:
    return tuple(int(colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


# ---------- text layout: words carry their own colour and per-glyph font fallback ----------

def parse_accented_words(headline: str) -> list[tuple[str, bool]]:
    words, accented = [], False
    for token in headline.split():
        core = token.strip(".,!?:;'\"()")
        accented = accented or core.startswith("*")
        words.append((token.replace("*", ""), accented))
        if core.endswith("*") and (len(core) > 1 or not core.startswith("*")):
            accented = False
    return words


def glyph_runs(text: str, primary: tuple, size: int):
    """Split text into (substring, font) runs so glyphs missing from the primary font (₹, ₨) use Inter."""
    covered = glyph_coverage(primary[0])
    runs = []
    for char in text:
        font_spec = primary if ord(char) in covered or char == " " else FALLBACK_FONT
        if runs and runs[-1][1] == font_spec:
            runs[-1][0] += char
        else:
            runs.append([char, font_spec])
    return [(chunk, load_font(spec[0], spec[1], size)) for chunk, spec in runs]


def word_width(word: str, primary: tuple, size: int) -> int:
    return sum(int(font.getlength(chunk)) for chunk, font in glyph_runs(word, primary, size))


def wrap_words(words, primary, size, max_width):
    space = word_width(" ", primary, size) or size // 4
    lines, current, current_width = [], [], 0
    for word in words:
        width = word_width(word[0], primary, size)
        if current and current_width + space + width > max_width:
            lines.append(current)
            current, current_width = [], 0
        current_width += (space if current else 0) + width
        current.append(word)
    return lines + [current] if current else lines


def fit_headline(words, primary, box_width, box_height, max_lines, line_gap):
    for size in range(260, 28, -4):
        lines = wrap_words(words, primary, size, box_width)
        if len(lines) <= max_lines and len(lines) * size * (1 + line_gap) <= box_height:
            if all(word_width(w, primary, size) <= box_width for w, _ in words):
                return size, lines
    return 28, wrap_words(words, primary, 28, box_width)


def draw_text_block(canvas, lines, primary, size, origin, box_width, align, ink, accent, line_gap):
    """Headline with a soft drop shadow and a dark stroke so it reads at 160x90."""
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    text_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow_draw, text_draw = ImageDraw.Draw(shadow), ImageDraw.Draw(text_layer)
    stroke = max(2, size // 18)
    space = word_width(" ", primary, size) or size // 4
    x0, y = origin
    for line in lines:
        line_width = sum(word_width(w, primary, size) for w, _ in line) + space * (len(line) - 1)
        x = x0 + {"left": 0, "center": (box_width - line_width) // 2, "right": box_width - line_width}[align]
        for word, accented in line:
            for chunk, font in glyph_runs(word, primary, size):
                fill = accent if accented else ink
                shadow_draw.text((x + size // 20, y + size // 14), chunk, font=font, fill=(0, 0, 0, 200),
                                 stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
                text_draw.text((x, y), chunk, font=font, fill=fill, stroke_width=stroke, stroke_fill=(8, 8, 12, 255))
                x += int(font.getlength(chunk))
            x += space
        y += int(size * (1 + line_gap))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(size // 10)))
    canvas.alpha_composite(text_layer)
    return y


# ---------- background, grading and decoration ----------

def cover_fit(image: Image.Image, size, focus) -> Image.Image:
    return ImageOps.fit(image.convert("RGB"), size, Image.LANCZOS, centering=tuple(focus))


def brand_gradient(size, theme: ChannelTheme, accent_rgb) -> Image.Image:
    width, height = size
    base = Image.new("RGB", size, hex_rgb(theme.background))
    glow = Image.new("L", size, 0)
    ImageDraw.Draw(glow).ellipse((int(-width * 0.2), int(-height * 0.4), int(width * 0.9), int(height * 0.9)), fill=70)
    return Image.composite(Image.new("RGB", size, accent_rgb), base, glow.filter(ImageFilter.GaussianBlur(width // 6)))


def grade(image: Image.Image, theme: ChannelTheme) -> Image.Image:
    image = ImageEnhance.Contrast(image).enhance(1.18)
    image = ImageEnhance.Color(image).enhance(0.92)
    tint = Image.new("RGB", image.size, hex_rgb(theme.background))
    return Image.blend(image, tint, 0.18)


def vignette(size, strength=170) -> Image.Image:
    width, height = size
    mask = Image.new("L", size, strength)
    ImageDraw.Draw(mask).ellipse((int(-width * 0.15), int(-height * 0.25), int(width * 1.15), int(height * 1.25)), fill=0)
    return mask.filter(ImageFilter.GaussianBlur(min(size) // 5))


def side_shade(size, text_side) -> Image.Image:
    """Darkens the side the text sits on so the headline always has contrast."""
    if text_side == "center":
        return Image.new("L", size, 105)
    # linear_gradient runs dark (top) to light (bottom); turn it so the text side gets the most shade.
    if text_side == "bottom":
        return Image.linear_gradient("L").resize(size).point(lambda value: min(235, max(0, int((value - 110) * 1.7))))
    ramp = Image.linear_gradient("L").rotate(-90 if text_side == "left" else 90).resize(size)
    return ramp.point(lambda value: int(value * 0.8))


def paste_subject(canvas, subject_path, format_name, text_side, accent_rgb):
    subject = Image.open(subject_path).convert("RGBA")
    width, height = canvas.size
    target_height = int(height * (0.92 if format_name == "long" else 0.5))
    subject = subject.resize((int(subject.width * target_height / subject.height), target_height), Image.LANCZOS)
    if format_name == "long":
        x = width - subject.width - 30 if text_side == "left" else 30
        y = height - subject.height
    else:
        x, y = (width - subject.width) // 2, SHORT_SAFE_BOX[3] - subject.height
    rim = Image.new("RGBA", subject.size, accent_rgb + (0,))
    rim.putalpha(subject.getchannel("A").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)))
    canvas.alpha_composite(rim, (x, y))
    canvas.alpha_composite(subject, (x, y))


def draw_kicker(canvas, text, x, y, theme, accent_rgb, size, align, box_width):
    font = load_font(theme.label_font[0], theme.label_font[1], size)
    draw = ImageDraw.Draw(canvas)
    spaced = " ".join(text.upper())
    text_width = int(font.getlength(spaced))
    left = x + {"left": 0, "center": (box_width - text_width) // 2, "right": box_width - text_width}[align]
    draw.rectangle((left, y + size + 10, left + min(text_width, size * 4), y + size + 14), fill=accent_rgb)
    draw.text((left, y), spaced, font=font, fill=accent_rgb, stroke_width=2, stroke_fill=(0, 0, 0))
    return y + size + 34


def draw_badge(canvas, text, theme, accent_rgb, format_name):
    size = 34 if format_name == "long" else 44
    font = load_font(theme.label_font[0], theme.label_font[1], size)
    draw = ImageDraw.Draw(canvas)
    pad_x, pad_y = size // 2, size // 4
    width = int(font.getlength(text)) + pad_x * 2
    x, y = canvas.width - width - 36, 36 if format_name == "long" else SHORT_SAFE_BOX[1] - size - pad_y * 2 - 20
    draw.rounded_rectangle((x, y, x + width, y + size + pad_y * 2), radius=8, fill=accent_rgb)
    draw.text((x + pad_x, y + pad_y - size // 10), text, font=font, fill=hex_rgb(theme.background))


def draw_gold_frame(canvas, accent_rgb):
    inset = 14
    ImageDraw.Draw(canvas).rectangle((inset, inset, canvas.width - inset, canvas.height - inset), outline=accent_rgb + (150,), width=2)


# ---------- one thumbnail ----------

def render_thumbnail(spec: dict, theme: ChannelTheme, base_dir: Path) -> Path:
    format_name = spec.get("format", "long")
    size = CANVAS_SIZES[format_name]
    accent_hex = theme.accents[spec.get("accent", "gold")]
    accent_rgb = hex_rgb(accent_hex)
    text_side = "center" if format_name == "short" else spec.get("text_side", "left")

    if spec.get("background"):
        background = grade(cover_fit(Image.open(base_dir / spec["background"]), size, spec.get("focus", (0.5, 0.45))), theme)
    else:
        background = brand_gradient(size, theme, accent_rgb)
    canvas = background.convert("RGBA")
    darkness = Image.new("RGBA", size, (0, 0, 0, 255))
    canvas = Image.composite(darkness, canvas, vignette(size)).convert("RGBA")
    canvas = Image.composite(darkness, canvas, side_shade(size, text_side)).convert("RGBA")

    if spec.get("subject"):
        paste_subject(canvas, base_dir / spec["subject"], format_name, text_side, accent_rgb)

    if format_name == "long" and text_side == "bottom":
        box_width = int(size[0] * 0.9)
        box_left, box_top = (size[0] - box_width) // 2, int(size[1] * 0.5)
        box_height, max_lines = size[1] - box_top - 30, 2
    elif format_name == "long":
        box_width = int(size[0] * (0.58 if text_side != "center" else 0.86))
        box_left = {"left": 64, "right": size[0] - box_width - 64, "center": (size[0] - box_width) // 2}[text_side]
        box_top, box_height, max_lines = 70, size[1] - 140, 3
    else:
        box_left, box_top = SHORT_SAFE_BOX[0], SHORT_SAFE_BOX[1] + 40
        box_width, box_height, max_lines = SHORT_SAFE_BOX[2] - SHORT_SAFE_BOX[0], SHORT_SAFE_BOX[3] - box_top - 120, 4

    align = "center" if text_side in ("center", "bottom") else text_side
    primary = theme.serif_font if spec.get("headline_style") == "serif" else theme.impact_font
    line_gap = 0.05 if primary == theme.impact_font else 0.12
    words = parse_accented_words(spec["headline"].upper() if primary == theme.impact_font else spec["headline"])
    headline_size, lines = fit_headline(words, primary, box_width, box_height - 90, max_lines, line_gap)

    block_height = len(lines) * headline_size * (1 + line_gap) + (90 if spec.get("kicker") else 0)
    y = box_top if format_name == "short" and spec.get("subject") else box_top + (box_height - block_height) // 2
    if spec.get("kicker"):
        y = draw_kicker(canvas, spec["kicker"], box_left, int(y), theme, accent_rgb, 30 if format_name == "long" else 40, align, box_width)
    draw_text_block(canvas, lines, primary, headline_size, (box_left, int(y)), box_width, align, theme.ink, accent_hex, line_gap)

    if spec.get("badge"):
        draw_badge(canvas, spec["badge"], theme, accent_rgb, format_name)
    if theme.gold_frame:
        draw_gold_frame(canvas, accent_rgb)

    out_path = base_dir / spec["out"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final = canvas.convert("RGB")
    for quality in (93, 88, 82, 75):
        final.save(out_path, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
        if out_path.stat().st_size <= MAX_JPEG_BYTES:
            break
    return out_path


def contact_sheet(paths: list[Path], destination: Path) -> None:
    """Every thumbnail at review size next to its phone-feed size (168x94 / 108x192)."""
    rows = []
    for path in paths:
        image = Image.open(path)
        review = ImageOps.contain(image, (640, 640))
        tiny = ImageOps.contain(image, (168, 94) if image.width > image.height else (108, 192))
        row = Image.new("RGB", (review.width + tiny.width + 60, max(review.height, tiny.height) + 40), (24, 24, 28))
        row.paste(review, (20, 20))
        row.paste(tiny, (review.width + 40, 20))
        rows.append(row)
    sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (24, 24, 28))
    top = 0
    for row in rows:
        sheet.paste(row, (0, top))
        top += row.height
    sheet.save(destination, "JPEG", quality=85)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    spec_path = Path(sys.argv[1]).resolve()
    job = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    theme = THEMES[job.get("theme", "night")]
    rendered = []
    for spec in job["thumbnails"]:
        if "file" in spec:                    # a finished image (publish-kit lists it here too): nothing to render
            continue
        path = render_thumbnail(spec, theme, spec_path.parent)
        rendered.append(path)
        print(f"thumbnail {path} ({path.stat().st_size // 1024} KB)")
    if rendered:
        sheet_path = spec_path.parent / "contact_sheet.jpg"
        contact_sheet(rendered, sheet_path)
        print(f"review    {sheet_path}")


if __name__ == "__main__":
    main()
