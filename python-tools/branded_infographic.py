"""
Branded Infographic Generator for GTM Signal Studio.

Produces card-based infographics using GSS brand guidelines.
Supports multiple layouts: cards, layers, comparison, checklist.

Usage:
    python branded_infographic.py <json_file> <output_path>

JSON input format:
{
    "layout": "cards",          # cards | layers | checklist
    "title": "Main Title",
    "subtitle": "Optional subtitle",
    "cards": [
        {"label": "Card Title", "body": "Description text", "color": "orange"},
        ...
    ],
    "cta": "Optional CTA text",
    "footer": "Optional footer text"
}

Card colors: orange, teal, white (maps to brand palette accents)
"""

import json
import os
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont

# ── Brand colours ──────────────────────────────────────────────
DARK_NAVY = (7, 32, 43)
SIGNAL_ORANGE = (241, 112, 33)
WHITE = (255, 255, 255)
DEEP_TEAL = (10, 61, 79)
MUTED_ORANGE = (196, 90, 26)
WARM_GREY = (138, 138, 138)
LIGHT_SLATE = (180, 199, 207)

# Card accent colours (subtle tinted backgrounds)
CARD_BG = {
    "orange": (30, 45, 55),
    "teal": (15, 50, 65),
    "white": (20, 40, 52),
    "default": (20, 40, 52),
}

CARD_ACCENT = {
    "orange": SIGNAL_ORANGE,
    "teal": LIGHT_SLATE,
    "white": WHITE,
    "default": SIGNAL_ORANGE,
}

# ── Paths ──────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.join(SCRIPT_DIR, "..", "..", "..")
FONT_DIR = os.path.join(ROOT_DIR, "brands", "gss", "brand_assets", "fonts")
LOGO_PATH = os.path.join(ROOT_DIR, "brands", "gss", "brand_assets", "gss-logo.png")

# ── Canvas ─────────────────────────────────────────────────────
WIDTH = 1080
HEIGHT = 1080
PADDING = 60
CONTENT_WIDTH = WIDTH - (PADDING * 2)


def load_font(name, size):
    """Load a font file from the brand fonts directory."""
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        print(f"[WARN] Font not found: {path}, using default")
        return ImageFont.load_default()


def add_noise_texture(img, opacity=8):
    """Add subtle noise grain to dark background."""
    import random
    pixels = img.load()
    w, h = img.size
    random.seed(42)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            noise = random.randint(-opacity, opacity)
            r, g, b = pixels[x, y]
            pixels[x, y] = (
                max(0, min(255, r + noise)),
                max(0, min(255, g + noise)),
                max(0, min(255, b + noise)),
            )
    return img


def draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def wrap_text(text, font, max_width, draw):
    """Wrap text to fit within max_width."""
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        test = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = test
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)
    return lines


def overlay_logo(img):
    """Overlay GSS logo in top-left corner."""
    try:
        logo = Image.open(LOGO_PATH).convert("RGBA")
        logo = logo.resize((60, 60), Image.LANCZOS)
        img.paste(logo, (PADDING, 30), logo)
    except Exception as e:
        print(f"[WARN] Could not overlay logo: {e}")
    return img


def render_cards_layout(data, img, draw):
    """Render card-based layout (like the preview image)."""
    # Fonts
    title_font = load_font("RobotoMono-Bold.ttf", 38)
    subtitle_font = load_font("Montserrat-Regular.ttf", 18)
    label_font = load_font("RobotoMono-SemiBold.ttf", 16)
    body_font = load_font("Montserrat-Regular.ttf", 15)
    cta_font = load_font("RobotoMono-Bold.ttf", 18)
    footer_font = load_font("Montserrat-Regular.ttf", 12)

    y = 110  # Start below logo area

    # ── Title ──
    title = data.get("title", "")
    title_lines = wrap_text(title, title_font, CONTENT_WIDTH, draw)
    for line in title_lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) / 2, y), line, fill=WHITE, font=title_font)
        y += bbox[3] - bbox[1] + 8
    y += 10

    # ── Subtitle ──
    subtitle = data.get("subtitle", "")
    if subtitle:
        bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) / 2, y), subtitle, fill=WARM_GREY, font=subtitle_font)
        y += bbox[3] - bbox[1] + 8
    y += 20

    # ── Orange divider ──
    draw.line([(PADDING + 40, y), (WIDTH - PADDING - 40, y)], fill=SIGNAL_ORANGE, width=2)
    y += 30

    # ── Cards ──
    cards = data.get("cards", [])
    num_cards = len(cards)

    if num_cards <= 3:
        cols = 1
        card_w = CONTENT_WIDTH - 40
    elif num_cards <= 6:
        cols = 2
        card_w = (CONTENT_WIDTH - 60) // 2
    else:
        cols = 3
        card_w = (CONTENT_WIDTH - 80) // 3

    gap = 20
    card_h_base = 120
    col_x_start = PADDING + 20 if cols == 1 else PADDING

    for i, card in enumerate(cards):
        col = i % cols
        row = i // cols

        x = col_x_start + col * (card_w + gap)
        cy = y + row * (card_h_base + gap)

        color_key = card.get("color", "default")
        bg = CARD_BG.get(color_key, CARD_BG["default"])
        accent = CARD_ACCENT.get(color_key, CARD_ACCENT["default"])

        # Card background
        draw_rounded_rect(draw, (x, cy, x + card_w, cy + card_h_base), radius=8, fill=bg, outline=DEEP_TEAL, width=1)

        # Accent bar on left
        draw.rectangle((x, cy + 8, x + 4, cy + card_h_base - 8), fill=accent)

        # Label
        label = card.get("label", "")
        draw.text((x + 16, cy + 12), label, fill=accent, font=label_font)

        # Body text
        body = card.get("body", "")
        body_lines = wrap_text(body, body_font, card_w - 32, draw)
        by = cy + 38
        for line in body_lines:
            draw.text((x + 16, by), line, fill=LIGHT_SLATE, font=body_font)
            by += 20

    # Calculate total card area height
    total_rows = (num_cards + cols - 1) // cols
    cards_bottom = y + total_rows * (card_h_base + gap)
    y = cards_bottom + 10

    # ── CTA ──
    cta = data.get("cta", "")
    if cta:
        cta_bbox = draw.textbbox((0, 0), cta, font=cta_font)
        cta_w = cta_bbox[2] - cta_bbox[0] + 40
        cta_h = cta_bbox[3] - cta_bbox[1] + 20
        cta_x = (WIDTH - cta_w) / 2
        cta_y = y

        draw_rounded_rect(draw, (cta_x, cta_y, cta_x + cta_w, cta_y + cta_h), radius=6, fill=SIGNAL_ORANGE)
        draw.text((cta_x + 20, cta_y + 8), cta, fill=WHITE, font=cta_font)
        y = cta_y + cta_h + 20

    # ── Footer ──
    footer = data.get("footer", "")
    if footer:
        bbox = draw.textbbox((0, 0), footer, font=footer_font)
        tw = bbox[2] - bbox[0]
        footer_y = HEIGHT - PADDING - 10
        draw.text(((WIDTH - tw) / 2, footer_y), footer, fill=WARM_GREY, font=footer_font)

    return img


def render_layers_layout(data, img, draw):
    """Render stacked layers layout (for frameworks like Buyer Readiness Stack)."""
    title_font = load_font("RobotoMono-Bold.ttf", 36)
    label_font = load_font("RobotoMono-Bold.ttf", 22)
    body_font = load_font("Montserrat-Regular.ttf", 16)
    footer_font = load_font("Montserrat-Regular.ttf", 12)

    y = 110

    # Title
    title = data.get("title", "")
    title_lines = wrap_text(title, title_font, CONTENT_WIDTH, draw)
    for line in title_lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) / 2, y), line, fill=WHITE, font=title_font)
        y += bbox[3] - bbox[1] + 8
    y += 30

    # Layers
    cards = data.get("cards", [])
    layer_h = 130
    layer_gap = 16

    for i, card in enumerate(cards):
        lx = PADDING + 20
        lw = CONTENT_WIDTH - 40

        # Layer background
        color_key = card.get("color", "default")
        bg = CARD_BG.get(color_key, CARD_BG["default"])
        accent = CARD_ACCENT.get(color_key, CARD_ACCENT["default"])

        draw_rounded_rect(draw, (lx, y, lx + lw, y + layer_h), radius=10, fill=bg, outline=DEEP_TEAL, width=1)

        # Layer number circle
        circle_x = lx + 30
        circle_y = y + layer_h // 2
        draw.ellipse((circle_x - 18, circle_y - 18, circle_x + 18, circle_y + 18), fill=accent)
        num_text = str(i + 1)
        num_bbox = draw.textbbox((0, 0), num_text, font=label_font)
        num_w = num_bbox[2] - num_bbox[0]
        num_h = num_bbox[3] - num_bbox[1]
        draw.text((circle_x - num_w / 2, circle_y - num_h / 2 - 2), num_text, fill=DARK_NAVY, font=label_font)

        # Label
        label = card.get("label", "")
        draw.text((lx + 65, y + 20), label, fill=accent, font=label_font)

        # Body
        body = card.get("body", "")
        body_lines = wrap_text(body, body_font, lw - 85, draw)
        by = y + 55
        for line in body_lines:
            draw.text((lx + 65, by), line, fill=LIGHT_SLATE, font=body_font)
            by += 22

        y += layer_h + layer_gap

        # Connector arrow between layers
        if i < len(cards) - 1:
            mid_x = WIDTH // 2
            draw.polygon(
                [(mid_x - 8, y - 10), (mid_x + 8, y - 10), (mid_x, y)],
                fill=SIGNAL_ORANGE,
            )
            y += 6

    # Footer
    footer = data.get("footer", "")
    if footer:
        bbox = draw.textbbox((0, 0), footer, font=footer_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) / 2, HEIGHT - PADDING - 10), footer, fill=WARM_GREY, font=footer_font)

    return img


def render_checklist_layout(data, img, draw):
    """Render checklist layout with checkmarks/crosses."""
    title_font = load_font("RobotoMono-Bold.ttf", 36)
    item_font = load_font("Montserrat-SemiBold.ttf", 18)
    footer_font = load_font("Montserrat-Regular.ttf", 12)

    y = 110

    # Title
    title = data.get("title", "")
    title_lines = wrap_text(title, title_font, CONTENT_WIDTH, draw)
    for line in title_lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) / 2, y), line, fill=WHITE, font=title_font)
        y += bbox[3] - bbox[1] + 8
    y += 40

    cards = data.get("cards", [])
    for card in cards:
        label = card.get("label", "")
        check = card.get("check", True)

        # Icon
        icon_color = (100, 200, 120) if check else (220, 80, 80)
        icon_text = "\u2713" if check else "\u2717"
        draw.text((PADDING + 20, y - 2), icon_text, fill=icon_color, font=load_font("RobotoMono-Bold.ttf", 24))

        # Text
        draw.text((PADDING + 60, y), label, fill=WHITE, font=item_font)
        y += 45

        # Subtle divider
        draw.line([(PADDING + 60, y), (WIDTH - PADDING - 20, y)], fill=DEEP_TEAL, width=1)
        y += 15

    # Footer
    footer = data.get("footer", "")
    if footer:
        bbox = draw.textbbox((0, 0), footer, font=footer_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) / 2, HEIGHT - PADDING - 10), footer, fill=WARM_GREY, font=footer_font)

    return img


def generate(data, output_path):
    """Main generation function."""
    # Create canvas
    img = Image.new("RGB", (WIDTH, HEIGHT), DARK_NAVY)
    add_noise_texture(img)
    draw = ImageDraw.Draw(img)

    layout = data.get("layout", "cards")

    if layout == "layers":
        render_layers_layout(data, img, draw)
    elif layout == "checklist":
        render_checklist_layout(data, img, draw)
    else:
        render_cards_layout(data, img, draw)

    # Overlay logo
    overlay_logo(img)

    # Save
    img.save(output_path, "PNG", quality=95)
    print(f"[TOOL: branded_infographic] Saved to {output_path}")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python branded_infographic.py <json_file> <output_path>")
        sys.exit(1)

    json_path = sys.argv[1]
    output_path = sys.argv[2]

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    generate(data, output_path)
