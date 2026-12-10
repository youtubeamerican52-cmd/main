#!/usr/bin/env python3
"""
High-FPS 1080p Animation & Video Compositor for ECONOMICS UNLOCKED (Episode 2)
Style: @PsychLoopTV (https://youtu.be/fnuokO-jw-8)
  - Minimalist hand-drawn characters (bold black ink outlines, white round heads, muted grey secondary crowd)
  - Alternating warm off-white paper canvas & dramatic dark spotlight canvas
  - Bold Montserrat ExtraBold headlines with punchy #E52828 red keywords
  - Smooth spring entrances, bobbing motion, animated charts/scales, Uzbek subtitle pill, chapter badge & progress bar
"""
import os
import sys
import json
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprites import (
    FONT_EXTRABOLD,
    FONT_BOLD,
    FONT_SEMIBOLD,
    FONT_MEDIUM,
    svg_character,
    svg_prop_money_bill,
    svg_prop_price_tag,
    svg_prop_grocery_bag,
    svg_prop_coffee_bread,
    svg_prop_factory,
    svg_prop_central_bank,
    svg_prop_lock_logo,
    svg_card_badge,
    render_svg_rgba,
)

W, H = 1920, 1080
FPS = 24


# ---------------------------------------------------------------------------
# Easing & Motion Helpers
# ---------------------------------------------------------------------------
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def ease_out_cubic(x: float) -> float:
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 3


def ease_out_back(x: float, s: float = 1.45) -> float:
    x = clamp(x)
    x -= 1.0
    return x * x * ((s + 1.0) * x + s) + 1.0


def ease_in_out(x: float) -> float:
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


# ---------------------------------------------------------------------------
# Pre-cached Backgrounds, Fonts & Sprites
# ---------------------------------------------------------------------------
def make_paper_bg() -> Image.Image:
    """Warm PsychLoop off-white canvas with subtle vignette and fine paper grain."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.65)
    dy = (yy - H * 0.48) / (H * 0.65)
    dist2 = np.clip(dx * dx + dy * dy, 0.0, 1.4)

    # Base #FAF8F3 -> #ECE7DB at edges
    r = 250.0 - 14.0 * dist2
    g = 248.0 - 17.0 * dist2
    b = 243.0 - 22.0 * dist2

    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 1.8, (H, W)).astype(np.float32)
    rgb = np.stack([
        np.clip(r + grain, 0, 255),
        np.clip(g + grain, 0, 255),
        np.clip(b + grain, 0, 255),
        np.full((H, W), 255.0, dtype=np.float32),
    ], axis=-1).astype(np.uint8)

    img = Image.fromarray(rgb)
    # Subtle notebook dot-grid for visual texture
    draw = ImageDraw.Draw(img)
    for gx in range(80, W, 80):
        for gy in range(80, H, 80):
            draw.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=(214, 208, 196, 120))
    return img


def make_dark_spotlight_bg() -> Image.Image:
    """Dramatic PsychLoop dark vignette canvas with warm golden center spotlight."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.42)
    dy = (yy - H * 0.50) / (H * 0.44)
    dist2 = dx * dx + dy * dy
    glow = np.exp(-dist2 * 1.15)

    r = 16.0 + 96.0 * glow
    g = 17.0 + 74.0 * glow
    b = 22.0 + 32.0 * glow

    rng = np.random.default_rng(99)
    grain = rng.normal(0.0, 1.4, (H, W)).astype(np.float32)
    rgb = np.stack([
        np.clip(r + grain, 0, 255),
        np.clip(g + grain, 0, 255),
        np.clip(b + grain, 0, 255),
        np.full((H, W), 255.0, dtype=np.float32),
    ], axis=-1).astype(np.uint8)
    return Image.fromarray(rgb)


class Assets:
    def __init__(self):
        print("Pre-rendering high-res vector sprites & backgrounds...")
        self.bg_paper = make_paper_bg()
        self.bg_dark = make_dark_spotlight_bg()

        # Fonts
        self.f_h1 = ImageFont.truetype(FONT_EXTRABOLD, 66)
        self.f_h1_big = ImageFont.truetype(FONT_EXTRABOLD, 82)
        self.f_h2 = ImageFont.truetype(FONT_BOLD, 42)
        self.f_badge = ImageFont.truetype(FONT_BOLD, 22)
        self.f_sub = ImageFont.truetype(FONT_SEMIBOLD, 30)
        self.f_label = ImageFont.truetype(FONT_EXTRABOLD, 34)
        self.f_small = ImageFont.truetype(FONT_BOLD, 25)
        self.f_num = ImageFont.truetype(FONT_EXTRABOLD, 52)

        # Characters
        self.char_happy = svg_character("happy", shirt="#3B82F6", pose="stand")
        self.char_confident = svg_character("confident", shirt="#3B82F6", jacket="#F59E0B", pose="point_right")
        self.char_open = svg_character("calm", shirt="#F59E0B", jacket="#FEF3C7", pose="arms_open")
        self.char_shocked = svg_character("shocked", shirt="#3B82F6", pose="shrug")
        self.char_confused = svg_character("confused", shirt="#3B82F6", pose="shrug")
        self.char_worried = svg_character("worried", shirt="#EF4444", pose="stand")
        self.char_grey = svg_character("sad_grey", pose="stand")
        self.char_grey_up = svg_character("sad_grey", pose="hold_up")

        # Props
        self.lock_closed = svg_prop_lock_logo(unlocked=False)
        self.lock_open = svg_prop_lock_logo(unlocked=True)
        self.bread = svg_prop_coffee_bread()
        self.tag_10k = svg_prop_price_tag("10 000 SO‘M", "#22C55E", "#FFFFFF")
        self.tag_12k = svg_prop_price_tag("12 000 SO‘M", "#E52828", "#FFFFFF")
        self.bill_100k = svg_prop_money_bill("100 000 SO‘M", 340, 180, "#22C55E")
        self.bag_full = svg_prop_grocery_bag("full")
        self.bag_sparse = svg_prop_grocery_bag("sparse")
        self.factory = svg_prop_factory()
        self.central_bank = svg_prop_central_bank()

        # Concept Cards
        self.card_energy = svg_card_badge("energy", "ELEKTR ENERGIYA", "Tarif va quvvat narxi ↑", "#F59E0B")
        self.card_transport = svg_card_badge("transport", "TRANSPORT", "Yoqilg‘i va logistika ↑", "#3B82F6")
        self.card_materials = svg_card_badge("materials", "XOMASHYO VA ISH", "Xomashyo va maosh ↑", "#E52828")

        self.card_food = svg_card_badge("food", "OZIQ-OVQAT", "Kundalik bozor savati ↑", "#EF4444")
        self.card_clothes = svg_card_badge("clothes", "KIYIM VA RO‘ZG‘OR", "Do‘kon narxlari ↑", "#3B82F6")
        self.card_services = svg_card_badge("services", "TRANSPORT VA XIZMAT", "Yo‘l kira va to‘lovlar ↑", "#10B981")

        self.card_prod = svg_card_badge("factory" if False else "supply", "ISHLAB CHIQARISH", "Yangi korxonalar va quvvat", "#22C55E")
        self.card_comp = svg_card_badge("competition", "SOG‘LOM RAQOBAT", "Monopoliyani kamaytirish", "#3B82F6")
        self.card_supply = svg_card_badge("services", "MAHSULOT TAKLIFI", "Bozorda tovar mo‘lligi", "#F59E0B")

        # Extra custom SVG props
        self.question_marks = render_svg_rgba('''
          <g filter="url(#drop)">
            <text x="65" y="120" font-family="Montserrat" font-weight="800" font-size="115" fill="#E52828" stroke="#18181B" stroke-width="5" transform="rotate(-14 65 80)">?</text>
            <text x="175" y="95" font-family="Montserrat" font-weight="800" font-size="92" fill="#F59E0B" stroke="#18181B" stroke-width="4.5" transform="rotate(12 175 65)">?</text>
          </g>
        ''', 260, 160)

        self.up_arrow_red = render_svg_rgba('''
          <g filter="url(#drop)">
            <path d="M 80 210 L 80 70 L 35 70 L 105 12 L 175 70 L 130 70 L 130 210 Z"
                  fill="#E52828" stroke="#18181B" stroke-width="7" stroke-linejoin="round"/>
          </g>
        ''', 210, 230)

        self.down_arrow_blue = render_svg_rgba('''
          <g filter="url(#drop)">
            <path d="M 80 15 L 80 155 L 35 155 L 105 215 L 175 155 L 130 155 L 130 15 Z"
                  fill="#3B82F6" stroke="#18181B" stroke-width="7" stroke-linejoin="round"/>
          </g>
        ''', 210, 230)


def paste_sprite(
    canvas: Image.Image,
    sprite: Image.Image,
    cx: float,
    cy: float,
    scale: float = 1.0,
    alpha: float = 1.0,
):
    if alpha <= 0.01 or scale <= 0.02:
        return
    sw = max(2, int(sprite.width * scale))
    sh = max(2, int(sprite.height * scale))
    img = sprite if (sw == sprite.width and sh == sprite.height) else sprite.resize((sw, sh), Image.Resampling.BILINEAR)
    if alpha < 0.995:
        img = img.copy()
        a = img.getchannel("A").point(lambda p: int(p * clamp(alpha)))
        img.putalpha(a)
    x0 = int(cx - sw / 2)
    y0 = int(cy - sh / 2)
    # Clip safely via alpha_composite
    canvas.alpha_composite(img, dest=(max(0, x0), max(0, y0)), source=(max(0, -x0), max(0, -y0)))


def draw_two_tone_headline(
    draw: ImageDraw.ImageDraw,
    parts: list[tuple[str, tuple[int, int, int]]],
    font: ImageFont.FreeTypeFont,
    y: int,
    cx: int = W // 2,
    progress: float = 1.0,
    dark_bg: bool = False,
):
    """Draws PsychLoop signature bold centered title with black/white + punchy red words."""
    if progress <= 0.01:
        return
    p = ease_out_cubic(progress)
    y_anim = int(y + (1.0 - p) * -28)
    alpha = int(255 * p)

    widths = []
    for txt, _ in parts:
        bbox = draw.textbbox((0, 0), txt, font=font)
        widths.append(bbox[2] - bbox[0])
    total_w = sum(widths)
    cur_x = cx - total_w // 2

    for (txt, col), w_part in zip(parts, widths):
        # Soft offset drop shadow
        sh_col = (0, 0, 0, int(alpha * (0.45 if dark_bg else 0.12)))
        draw.text((cur_x + 3, y_anim + 4), txt, font=font, fill=sh_col)
        draw.text((cur_x, y_anim), txt, font=font, fill=(col[0], col[1], col[2], alpha))
        cur_x += w_part


def draw_chrome_and_subtitles(
    canvas: Image.Image,
    assets: Assets,
    section_label: str,
    subtitle_text: str,
    global_t: float,
    total_dur: float,
    local_t: float,
    scene_dur: float,
    dark_bg: bool = False,
):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Top-left minimalist chapter pill
    pill_bg = (30, 32, 38, 232) if not dark_bg else (22, 24, 34, 238)
    pill_border = (24, 24, 27, 255) if not dark_bg else (250, 204, 21, 225)
    bbox = draw.textbbox((0, 0), section_label, font=assets.f_badge)
    pw = (bbox[2] - bbox[0]) + 58
    draw.rounded_rectangle((56, 36, 56 + pw, 80), radius=22, fill=pill_bg, outline=pill_border, width=2)
    draw.ellipse((74, 51, 88, 65), fill=(229, 40, 40, 255))
    draw.text((98, 45), section_label, font=assets.f_badge, fill=(255, 255, 255, 255))

    # Top-right subtle brand watermark
    wm_col = (24, 24, 27, 145) if not dark_bg else (255, 255, 255, 165)
    draw.text((W - 365, 45), "ECONOMICS UNLOCKED", font=assets.f_badge, fill=wm_col)

    # Clean Uzbek Subtitle Box at bottom with progressive word highlight
    words = subtitle_text.split()
    if words:
        speech_ratio = clamp(local_t / max(0.5, scene_dur - 0.55))
        active_word_idx = min(len(words) - 1, int(speech_ratio * len(words)))

        # Wrap into max 2 lines (~68 chars per line)
        lines = []
        cur_line = []
        cur_len = 0
        for idx_w, w_str in enumerate(words):
            if cur_len + len(w_str) + 1 > 68 and len(lines) == 0:
                lines.append(cur_line)
                cur_line = [(idx_w, w_str)]
                cur_len = len(w_str)
            else:
                cur_line.append((idx_w, w_str))
                cur_len += len(w_str) + 1
        if cur_line:
            lines.append(cur_line)

        box_h = 64 if len(lines) == 1 else 106
        box_y0 = H - box_h - 34
        draw.rounded_rectangle(
            (170, box_y0, W - 170, box_y0 + box_h),
            radius=20,
            fill=(18, 19, 24, 222),
            outline=(255, 255, 255, 45),
            width=2,
        )

        for l_i, line_items in enumerate(lines):
            full_str = " ".join(w_s for _, w_s in line_items)
            lb = draw.textbbox((0, 0), full_str, font=assets.f_sub)
            lw = lb[2] - lb[0]
            lx = (W - lw) // 2
            ly = box_y0 + (14 if len(lines) == 1 else 12 + l_i * 44)

            for idx_w, w_s in line_items:
                wb = draw.textbbox((0, 0), w_s + " ", font=assets.f_sub)
                ww = wb[2] - wb[0]
                if idx_w == active_word_idx:
                    draw.rounded_rectangle((lx - 5, ly - 2, lx + ww - 6, ly + 38), radius=8, fill=(229, 40, 40, 235))
                    w_col = (255, 255, 255, 255)
                elif idx_w < active_word_idx:
                    w_col = (255, 255, 255, 250)
                else:
                    w_col = (195, 200, 210, 215)
                draw.text((lx, ly), w_s, font=assets.f_sub, fill=w_col)
                lx += ww

    # Bottom red progress bar
    prog_w = int(W * clamp(global_t / max(1.0, total_dur)))
    draw.rectangle((0, H - 8, W, H), fill=(0, 0, 0, 70))
    draw.rectangle((0, H - 8, prog_w, H), fill=(229, 40, 40, 255))
    canvas.alpha_composite(overlay)


def draw_rounded_card(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill=(255, 255, 255, 245),
    outline=(24, 24, 27, 255),
    radius: int = 26,
    width: int = 6,
):
    draw.rounded_rectangle((x0 + 5, y0 + 8, x1 + 5, y1 + 8), radius=radius, fill=(0, 0, 0, 32))
    draw.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------------------
# 15 Custom Scene Renderers (Following every line of the PDF Scenario)
# ---------------------------------------------------------------------------
def render_scene_frame(
    scene_id: str,
    local_t: float,
    scene_dur: float,
    global_t: float,
    total_dur: float,
    section: str,
    subtitle: str,
    a: Assets,
) -> Image.Image:
    bob = math.sin(local_t * 3.2) * 7.0
    pulse = 1.0 + 0.035 * math.sin(local_t * 4.5)

    dark_scenes = {"s01_title", "s04_intro_roadmap", "s09_cause3_money", "s11_impact_income", "s15_outro"}
    is_dark = scene_id in dark_scenes
    canvas = (a.bg_dark if is_dark else a.bg_paper).copy()
    draw = ImageDraw.Draw(canvas, "RGBA")

    INK = (24, 24, 27)
    WHITE = (255, 255, 255)
    RED = (229, 40, 40)
    GOLD = (250, 204, 21)
    GREEN = (22, 163, 74)
    BLUE = (37, 99, 235)

    # -----------------------------------------------------------------------
    # S01: TITLE / CHANNEL OPENER (Dark Spotlight Style like PsychLoop)
    # -----------------------------------------------------------------------
    if scene_id == "s01_title":
        draw_two_tone_headline(
            draw,
            [("ECONOMICS ", WHITE), ("UNLOCKED", RED)],
            a.f_h1_big, 118, progress=local_t / 0.7, dark_bg=True
        )
        unlocked = local_t > 1.8
        lock_sp = a.lock_open if unlocked else a.lock_closed
        sc_pop = ease_out_back(local_t / 0.75) * (1.06 if (1.8 < local_t < 2.2) else 1.0)
        paste_sprite(canvas, lock_sp, W // 2 - 250, 515 + bob * 0.6, scale=1.05 * sc_pop)
        paste_sprite(canvas, a.char_open, W // 2 + 230, 540 + bob, scale=0.92 * ease_out_back((local_t - 0.35) / 0.7))

        if local_t > 1.2:
            p2 = ease_out_cubic((local_t - 1.2) / 0.7)
            draw_rounded_card(draw, 330, 760, W - 330, 885, fill=(30, 33, 42, int(240 * p2)), outline=(250, 204, 21, int(255 * p2)))
            draw.text(
                (W // 2, 822),
                "2-VIDEO: INFLYATSIYA NIMA VA NEGA NARXLAR OSHIB BORADI?",
                font=a.f_h2 if False else a.f_label,
                fill=(250, 204, 21, int(255 * p2)),
                anchor="mm",
            )

    # -----------------------------------------------------------------------
    # S02: INTRO HOOK — Kecha 10 000 so'm -> Bugun 12 000 so'm
    # -----------------------------------------------------------------------
    elif scene_id == "s02_intro_hook":
        draw_two_tone_headline(
            draw,
            [("KECHA ", INK), ("10 000 SO‘M", GREEN), ("  —  BUGUN ", INK), ("12 000 SO‘M", RED)],
            a.f_h1, 115, progress=local_t / 0.65
        )
        # Left card: KECHA
        p_left = ease_out_back((local_t - 0.25) / 0.65)
        if p_left > 0.02:
            draw_rounded_card(draw, 190, 255, 830, 835)
            draw.text((510, 315), "KECHA", font=a.f_label, fill=(82, 82, 91, 255), anchor="mm")
            paste_sprite(canvas, a.bread, 510, 495 + bob * 0.5, scale=0.95 * p_left)
            paste_sprite(canvas, a.tag_10k, 510, 725, scale=0.95 * p_left)

        # Right card: BUGUN (appears when speaker says "bugun 12 000 so'mga")
        p_right = ease_out_back((local_t - 2.6) / 0.65)
        if p_right > 0.02:
            draw_rounded_card(draw, 1090, 255, 1730, 835, fill=(255, 245, 245, 250), outline=(229, 40, 40, 255))
            draw.text((1410, 315), "BUGUN (+20%)", font=a.f_label, fill=(229, 40, 40, 255), anchor="mm")
            paste_sprite(canvas, a.bread, 1410, 495 + bob * 0.5, scale=0.95 * p_right)
            paste_sprite(canvas, a.tag_12k, 1410, 725, scale=1.02 * p_right * pulse)

        # Center arrow
        if local_t > 2.2:
            pa = ease_out_cubic((local_t - 2.2) / 0.5)
            draw.line((865, 540, 1045, 540), fill=(24, 24, 27, int(255 * pa)), width=10)
            draw.polygon([(1035, 515), (1075, 540), (1035, 565)], fill=(229, 40, 40, int(255 * pa)))

    # -----------------------------------------------------------------------
    # S03: INTRO QUESTION — Mahsulot o'zgarmadi, lekin narxi oshdi -> INFLYATSIYA
    # -----------------------------------------------------------------------
    elif scene_id == "s03_intro_question":
        show_inf = local_t > 4.6
        if not show_inf:
            draw_two_tone_headline(
                draw,
                [("MAHSULOT O‘ZGARMADI. ", INK), ("NEGA NARX OSHDI?", RED)],
                a.f_h1, 115, progress=local_t / 0.6
            )
        else:
            draw_two_tone_headline(
                draw,
                [("BU HODISA — ", INK), ("INFLYATSIYA", RED)],
                a.f_h1_big, 110, progress=(local_t - 4.6) / 0.5
            )

        paste_sprite(canvas, a.char_confused if not show_inf else a.char_shocked, 560, 565 + bob, scale=0.98 * ease_out_back(local_t / 0.6))
        paste_sprite(canvas, a.question_marks, 575, 290 + bob * 1.4, scale=0.95 * ease_out_back((local_t - 0.3) / 0.6))

        # Product + rising price tag on right
        paste_sprite(canvas, a.bread, 1290, 590, scale=1.05)
        rise = ease_in_out((local_t - 1.2) / 2.8) * 140
        paste_sprite(canvas, a.tag_12k, 1290, 450 - rise, scale=0.98 * pulse)
        if local_t > 1.5:
            paste_sprite(canvas, a.up_arrow_red, 1560, 470 - rise * 0.6, scale=0.82 * ease_out_back((local_t - 1.5) / 0.5))

    # -----------------------------------------------------------------------
    # S04: ROADMAP — 3 Key Questions We Will Unlock Today (Dark Spotlight)
    # -----------------------------------------------------------------------
    elif scene_id == "s04_intro_roadmap":
        draw_two_tone_headline(
            draw,
            [("BUGUN NIMANI ", WHITE), ("O‘RGANAMIZ?", GOLD)],
            a.f_h1, 112, progress=local_t / 0.6, dark_bg=True
        )
        steps = [
            ("01", "INFLYATSIYA NIMA?", "Xarid qobiliyati siri", (59, 130, 246), 0.4),
            ("02", "ASOSIY SABABLAR", "3 ta iqtisodiy omil", (229, 40, 40), 2.1),
            ("03", "HAYOTGA TA’SIRI", "Oila va nazorat yo‘llari", (34, 197, 94), 3.8),
        ]
        for idx_s, (num, stitle, ssub, scol, t_appear) in enumerate(steps):
            ps = ease_out_back((local_t - t_appear) / 0.65)
            if ps > 0.02:
                cx_card = 380 + idx_s * 580
                cy_card = int(545 + (1.0 - ps) * 80)
                draw_rounded_card(draw, cx_card - 245, cy_card - 195, cx_card + 245, cy_card + 195, fill=(250, 248, 243, 250))
                draw.rounded_rectangle((cx_card - 70, cy_card - 155, cx_card + 70, cy_card - 85), radius=18, fill=(*scol, 255))
                draw.text((cx_card, cy_card - 120), num, font=a.f_num, fill=(255, 255, 255, 255), anchor="mm")
                draw.text((cx_card, cy_card + 15), stitle, font=a.f_label, fill=(24, 24, 27, 255), anchor="mm")
                draw.text((cx_card, cy_card + 75), ssub, font=a.f_small, fill=(82, 82, 91, 255), anchor="mm")

    # -----------------------------------------------------------------------
    # S05: DEFINITION — Narx darajasi ↑  vs  Xarid qobiliyati ↓ (Animated Seesaw)
    # -----------------------------------------------------------------------
    elif scene_id == "s05_def_core":
        draw_two_tone_headline(
            draw,
            [("NARXLAR ", INK), ("OSHADI ↑", RED), ("  —  PUL QADRI ", INK), ("TUSHADI ↓", BLUE)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        tilt = ease_in_out((local_t - 1.5) / 4.0) * 0.24  # radians
        piv_x, piv_y = W // 2, 640
        beam_len = 520
        lx = piv_x - math.cos(tilt) * beam_len
        ly = piv_y - math.sin(tilt) * beam_len  # goes UP when tilt > 0 -> wait: sin>0 means ly < piv_y -> UP!
        rx = piv_x + math.cos(tilt) * beam_len
        ry = piv_y + math.sin(tilt) * beam_len  # goes DOWN!

        # Fulcrum triangle
        draw.polygon([(piv_x - 75, 795), (piv_x + 75, 795), (piv_x, piv_y)], fill=(55, 65, 81, 255), outline=(24, 24, 27, 255), width=6)
        # Seesaw beam
        draw.line((lx, ly, rx, ry), fill=(24, 24, 27, 255), width=16)
        draw.ellipse((piv_x - 18, piv_y - 18, piv_x + 18, piv_y + 18), fill=(250, 204, 21, 255), outline=(24, 24, 27, 255), width=5)

        # Left side: Prices rising UP
        paste_sprite(canvas, a.tag_12k, lx, ly - 95, scale=0.95)
        paste_sprite(canvas, a.up_arrow_red, lx - 185, ly - 105, scale=0.72)
        draw.text((int(lx), int(ly + 55)), "UMUMIY NARXLAR", font=a.f_small, fill=(229, 40, 40, 255), anchor="mm")

        # Right side: Purchasing power sinking DOWN
        paste_sprite(canvas, a.bill_100k, rx, ry - 90, scale=0.95)
        paste_sprite(canvas, a.down_arrow_blue, rx + 195, ry - 90, scale=0.72)
        draw.text((int(rx), int(ry + 55)), "XARID QOBILIYATI", font=a.f_small, fill=(37, 99, 235, 255), anchor="mm")

    # -----------------------------------------------------------------------
    # S06: 100 000 SO'M EXAMPLE — Full Basket vs Almost Empty Basket
    # -----------------------------------------------------------------------
    elif scene_id == "s06_def_example":
        draw_two_tone_headline(
            draw,
            [("100 000 SO‘M: ", GREEN), ("AVVAL VA ", INK), ("HOZIR", RED)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        # Left Panel: AVVAL
        p1 = ease_out_back((local_t - 0.3) / 0.65)
        if p1 > 0.02:
            draw_rounded_card(draw, 160, 245, 880, 845)
            draw.text((520, 298), "AVVAL (To‘la savat)", font=a.f_label, fill=(22, 163, 74, 255), anchor="mm")
            paste_sprite(canvas, a.bill_100k, 360, 470, scale=0.78 * p1)
            paste_sprite(canvas, a.bag_full, 665, 595 + bob * 0.4, scale=1.02 * p1)
            paste_sprite(canvas, a.char_happy, 330, 685 + bob * 0.5, scale=0.52 * p1)

        # Right Panel: VAQT O'TISHI BILAN
        p2 = ease_out_back((local_t - 4.5) / 0.7)
        if p2 > 0.02:
            draw_rounded_card(draw, 1040, 245, 1760, 845, fill=(255, 246, 246, 250), outline=(229, 40, 40, 255))
            draw.text((1400, 298), "HOZIR (Kam mahsulot)", font=a.f_label, fill=(229, 40, 40, 255), anchor="mm")
            paste_sprite(canvas, a.bill_100k, 1235, 470, scale=0.78 * p2)
            paste_sprite(canvas, a.bag_sparse, 1545, 595 + bob * 0.4, scale=1.02 * p2)
            paste_sprite(canvas, a.char_shocked, 1215, 685 + bob * 0.5, scale=0.52 * p2)

    # -----------------------------------------------------------------------
    # S07: CAUSE 1 — TALABNING OSHISHI (Demand-Pull: Crowd vs Scarce Goods)
    # -----------------------------------------------------------------------
    elif scene_id == "s07_cause1_demand":
        draw_two_tone_headline(
            draw,
            [("1-SABAB: ", INK), ("TALABNING OSHISHI", RED)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        # Crowd of eager buyers on the left (PsychLoop grey characters + main blue character)
        positions = [(250, 585, 0.72, 0.3), (420, 560, 0.76, 0.6), (595, 590, 0.72, 0.9), (775, 565, 0.84, 1.2)]
        for idx_c, (cx_c, cy_c, sc_c, t_c) in enumerate(positions):
            pc = ease_out_back((local_t - t_c) / 0.55)
            sp = a.char_confident if idx_c == 3 else a.char_grey_up
            paste_sprite(canvas, sp, cx_c, cy_c + math.sin(local_t * 3.5 + idx_c) * 6, scale=sc_c * pc)

        draw.text((515, 825), "KO‘P XARIDORLAR (Yuqori talab)", font=a.f_small, fill=(24, 24, 27, 255), anchor="mm")

        # Scarce shelf on the right
        ps = ease_out_back((local_t - 2.0) / 0.65)
        if ps > 0.02:
            draw_rounded_card(draw, 1110, 320, 1730, 815)
            draw.rectangle((1170, 590, 1670, 612), fill=(120, 82, 48, 255), outline=(24, 24, 27, 255), width=5)
            paste_sprite(canvas, a.bread, 1420, 495, scale=0.88 * ps)
            draw.text((1420, 665), "KAM MAHSULOT (Tanqislik)", font=a.f_small, fill=(82, 82, 91, 255), anchor="mm")
            if local_t > 5.0:
                pt = ease_out_back((local_t - 5.0) / 0.55)
                paste_sprite(canvas, a.up_arrow_red, 1625, 420, scale=0.78 * pt * pulse)
                paste_sprite(canvas, a.tag_12k, 1420, 748, scale=0.82 * pt)

    # -----------------------------------------------------------------------
    # S08: CAUSE 2 — ISHLAB CHIQARISH XARAJATLARI (Cost-Push)
    # -----------------------------------------------------------------------
    elif scene_id == "s08_cause2_cost":
        draw_two_tone_headline(
            draw,
            [("2-SABAB: ", INK), ("ISHLAB CHIQARISH XARAJATLARI", RED)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        cards = [
            (a.card_energy, 330, 385, 1.0),
            (a.card_transport, 330, 660, 2.5),
            (a.card_materials, 745, 520, 4.0),
        ]
        for c_img, cx_c, cy_c, t_c in cards:
            pc = ease_out_back((local_t - t_c) / 0.6)
            paste_sprite(canvas, c_img, cx_c, cy_c, scale=0.92 * pc)

        # Arrow into Factory -> Higher Price Tag
        pf = ease_out_back((local_t - 0.5) / 0.65)
        paste_sprite(canvas, a.factory, 1285, 515, scale=1.02 * pf)
        draw.text((1285, 720), "KORXONA XARAJATI ↑", font=a.f_small, fill=(24, 24, 27, 255), anchor="mm")

        if local_t > 6.2:
            pp = ease_out_back((local_t - 6.2) / 0.6)
            paste_sprite(canvas, a.up_arrow_red, 1655, 435, scale=0.82 * pp * pulse)
            paste_sprite(canvas, a.tag_12k, 1655, 635, scale=0.88 * pp)

    # -----------------------------------------------------------------------
    # S09: CAUSE 3 — PUL MASSASINING TEZ O'SISHI (Dark Spotlight)
    # -----------------------------------------------------------------------
    elif scene_id == "s09_cause3_money":
        draw_two_tone_headline(
            draw,
            [("3-SABAB: ", WHITE), ("PUL MASSASINING ", GOLD), ("TEZ O‘SISHI", RED)],
            a.f_h1, 112, progress=local_t / 0.65, dark_bg=True
        )
        # Left column: Rapidly stacking banknotes
        draw_rounded_card(draw, 200, 255, 900, 835, fill=(30, 34, 44, 240), outline=(34, 197, 94, 255))
        draw.text((550, 312), "PUL MIQDORI (Juda tez o‘smoqda)", font=a.f_small, fill=(134, 239, 172, 255), anchor="mm")
        n_bills = min(6, max(1, int((local_t - 0.5) * 0.95) + 1))
        for bi in range(n_bills):
            pb = ease_out_back((local_t - (0.4 + bi * 0.85)) / 0.45)
            bx = 420 + (bi % 2) * 240
            by = 700 - (bi // 2) * 125
            paste_sprite(canvas, a.bill_100k, bx, by, scale=0.72 * pb)

        # Right column: Limited goods
        draw_rounded_card(draw, 1020, 255, 1720, 835, fill=(30, 34, 44, 240), outline=(229, 40, 40, 255))
        draw.text((1370, 312), "TOVAR VA XIZMATLAR (Kam o‘smoqda)", font=a.f_small, fill=(252, 165, 165, 255), anchor="mm")
        paste_sprite(canvas, a.bread, 1270, 565 + bob * 0.5, scale=0.95)
        if local_t > 5.2:
            pt = ease_out_back((local_t - 5.2) / 0.6)
            paste_sprite(canvas, a.up_arrow_red, 1545, 515, scale=0.88 * pt * pulse)
            draw.text((1370, 765), "INFLYATSION BOSIM KUCHAYADI!", font=a.f_small, fill=(250, 204, 21, int(255 * pt)), anchor="mm")

    # -----------------------------------------------------------------------
    # S10: DAILY LIFE IMPACT — Oziq-ovqat, Kiyim-kechak, Transport va Xizmatlar
    # -----------------------------------------------------------------------
    elif scene_id == "s10_impact_daily":
        draw_two_tone_headline(
            draw,
            [("KUNDALIK HAYOTGA ", INK), ("QANDAY TA’SIR QILADI?", RED)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        paste_sprite(canvas, a.char_worried, 340, 575 + bob, scale=0.92 * ease_out_back(local_t / 0.65))

        items = [
            (a.card_food, 830, 540, 2.2),
            (a.card_clothes, 1235, 540, 4.4),
            (a.card_services, 1640, 540, 6.6),
        ]
        for c_img, cx_i, cy_i, t_i in items:
            pi = ease_out_back((local_t - t_i) / 0.65)
            paste_sprite(canvas, c_img, cx_i, cy_i + bob * 0.35, scale=0.96 * pi)
            if local_t > t_i + 0.6:
                paste_sprite(canvas, a.up_arrow_red, cx_i + 125, cy_i - 125, scale=0.45 * pulse)

    # -----------------------------------------------------------------------
    # S11: INCOME VS PRICES CHART — Oila turmush darajasi (Dark Spotlight)
    # -----------------------------------------------------------------------
    elif scene_id == "s11_impact_income":
        draw_two_tone_headline(
            draw,
            [("DAROMAD ", GOLD), ("VA ", WHITE), ("NARXLAR FARQI", RED)],
            a.f_h1, 110, progress=local_t / 0.65, dark_bg=True
        )
        # Animated Chart Card
        draw_rounded_card(draw, 170, 245, 1230, 835, fill=(250, 248, 243, 252))
        # Axes
        ox, oy = 270, 745
        ax_w, ax_h = 840, 410
        draw.line((ox, oy - ax_h, ox, oy), fill=(24, 24, 27, 255), width=6)
        draw.line((ox, oy, ox + ax_w, oy), fill=(24, 24, 27, 255), width=6)

        prog = ease_in_out((local_t - 0.8) / 6.5)
        cur_w = int(ax_w * prog)
        if cur_w > 12:
            # Red line: NARXLAR steeply rising
            pts_price = []
            pts_inc = []
            steps_n = max(2, cur_w // 16)
            for s_i in range(steps_n + 1):
                u = (s_i / steps_n) * prog
                px = ox + int(u * ax_w)
                py_p = oy - int(70 + (u ** 1.35) * 315)
                py_i = oy - int(70 + u * 80)
                pts_price.append((px, py_p))
                pts_inc.append((px, py_i))

            # Shaded purchasing-power loss gap
            if len(pts_price) >= 2:
                poly = pts_price + list(reversed(pts_inc))
                draw.polygon(poly, fill=(229, 40, 40, 48))
                draw.line(pts_price, fill=(229, 40, 40, 255), width=10)
                draw.line(pts_inc, fill=(37, 99, 235, 255), width=10)
                draw.text((pts_price[-1][0] - 20, pts_price[-1][1] - 34), "NARXLAR ↑", font=a.f_small, fill=(229, 40, 40, 255), anchor="rm")
                draw.text((pts_inc[-1][0] - 20, pts_inc[-1][1] + 32), "DAROMAD →", font=a.f_small, fill=(37, 99, 235, 255), anchor="rm")

        # Family characters on right
        paste_sprite(canvas, a.char_worried, 1465, 565 + bob * 0.6, scale=0.82)
        paste_sprite(canvas, a.char_grey, 1695, 610 + bob * 0.6, scale=0.68)
        draw.text((1575, 815), "OILA TURMUSH DARAJASI", font=a.f_small, fill=(250, 204, 21, 255), anchor="mm")

    # -----------------------------------------------------------------------
    # S12: CENTRAL BANK CONTROL — Foiz stavkasi & Pul-kredit siyosati
    # -----------------------------------------------------------------------
    elif scene_id == "s12_control_cb":
        draw_two_tone_headline(
            draw,
            [("MARKAZIY BANK ", BLUE), ("VA ", INK), ("PUL-KREDIT SIYOSATI", RED)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        paste_sprite(canvas, a.central_bank, 495, 545, scale=1.08 * ease_out_back(local_t / 0.7))

        # Policy Control Dial Card on Right
        p_dial = ease_out_back((local_t - 2.2) / 0.7)
        if p_dial > 0.02:
            draw_rounded_card(draw, 930, 265, 1750, 825)
            draw.text((1340, 328), "FOIZ STAVKASI VA NAZORAT", font=a.f_label, fill=(24, 24, 27, 255), anchor="mm")

            # Gauge arc (top semicircle: 180 deg = left, 270 deg = top, 360 deg = right)
            gx, gy, gr = 1340, 610, 165
            draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=180, end=360, fill=(226, 232, 240, 255), width=30)
            draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=180, end=245, fill=(34, 197, 94, 255), width=30)
            draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=245, end=305, fill=(250, 204, 21, 255), width=30)
            draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=305, end=360, fill=(229, 40, 40, 255), width=30)

            # Animated needle stabilizing from hot red (right, 338 deg) to balanced green (left-top, 218 deg)
            needle_prog = ease_in_out((local_t - 3.0) / 8.5)
            ang_deg = 338.0 - needle_prog * 120.0
            ang_rad = math.radians(ang_deg)
            nx = gx + math.cos(ang_rad) * (gr - 26)
            ny = gy + math.sin(ang_rad) * (gr - 26)
            draw.line((gx, gy, nx, ny), fill=(24, 24, 27, 255), width=10)
            draw.ellipse((gx - 18, gy - 18, gx + 18, gy + 18), fill=(229, 40, 40, 255), outline=(24, 24, 27, 255), width=5)

            status_txt = "NARXLAR BARQARORLIGI TA’MINLANADI!" if needle_prog > 0.62 else "FOIZ STAVKASI SOZLANMOQDA..."
            status_col = (22, 163, 74, 255) if needle_prog > 0.62 else (217, 119, 6, 255)
            draw.text((1340, 735), status_txt, font=a.f_small, fill=status_col, anchor="mm")

    # -----------------------------------------------------------------------
    # S13: SUPPLY & COMPETITION — Ishlab chiqarish, Raqobat, Taklif
    # -----------------------------------------------------------------------
    elif scene_id == "s13_control_supply":
        draw_two_tone_headline(
            draw,
            [("ISHLAB CHIQARISH, ", GREEN), ("RAQOBAT ", BLUE), ("VA TAKLIF", INK)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        pillars = [
            (a.card_prod, 410, 535, 0.4),
            (a.card_comp, 960, 535, 1.8),
            (a.card_supply, 1510, 535, 3.2),
        ]
        for c_img, cx_p, cy_p, t_p in pillars:
            pp = ease_out_back((local_t - t_p) / 0.65)
            paste_sprite(canvas, c_img, cx_p, cy_p + bob * 0.4, scale=1.08 * pp)

        if local_t > 4.2:
            pb = ease_out_cubic((local_t - 4.2) / 0.6)
            draw_rounded_card(draw, 440, 735, W - 440, 825, fill=(220, 252, 231, int(250 * pb)), outline=(22, 163, 74, int(255 * pb)))
            draw.text((W // 2, 780), "KO‘PROQ MAHSULOT + RAQOBAT = BARQAROR NARXLAR", font=a.f_small, fill=(20, 83, 45, int(255 * pb)), anchor="mm")

    # -----------------------------------------------------------------------
    # S14: SUMMARY — Xulosa: Inflyatsiyani tushunish = Oqilona moliyaviy qarorlar
    # -----------------------------------------------------------------------
    elif scene_id == "s14_summary":
        draw_two_tone_headline(
            draw,
            [("XULOSA: ", INK), ("MOLIYAVIY SAVODXONLIK", RED)],
            a.f_h1, 112, progress=local_t / 0.65
        )
        paste_sprite(canvas, a.char_confident, 430, 560 + bob, scale=0.98 * ease_out_back(local_t / 0.65))

        summary_rows = [
            ("1. Narxlar oshishi", "Vaqt davomida pulning xarid qobiliyati pasayadi", 0.8, (229, 40, 40)),
            ("2. Sabablar", "Yuqori talab, ishlab chiqarish xarajati va pul massasi", 3.8, (37, 99, 235)),
            ("3. To‘g‘ri qaror", "Daromad, xarajat va jamg‘armani oqilona rejalash!", 7.5, (22, 163, 74)),
        ]
        for r_idx, (r_title, r_desc, t_r, r_col) in enumerate(summary_rows):
            pr = ease_out_back((local_t - t_r) / 0.65)
            if pr > 0.02:
                ry0 = 270 + r_idx * 185
                rx_shift = int((1.0 - pr) * 90)
                draw_rounded_card(draw, 740 + rx_shift, ry0, 1750 + rx_shift, ry0 + 150)
                draw.rounded_rectangle((762 + rx_shift, ry0 + 22, 780 + rx_shift, ry0 + 128), radius=8, fill=(*r_col, 255))
                draw.text((810 + rx_shift, ry0 + 52), r_title, font=a.f_label, fill=(*r_col, 255), anchor="lm")
                draw.text((810 + rx_shift, ry0 + 106), r_desc, font=a.f_small, fill=(63, 63, 70, 255), anchor="lm")

    # -----------------------------------------------------------------------
    # S15: OUTRO — ECONOMICS UNLOCKED — Iqtisodiyot sirlarini ochamiz!
    # -----------------------------------------------------------------------
    elif scene_id == "s15_outro":
        draw_two_tone_headline(
            draw,
            [("ECONOMICS ", WHITE), ("UNLOCKED", RED)],
            a.f_h1_big, 115, progress=local_t / 0.65, dark_bg=True
        )
        paste_sprite(canvas, a.lock_open, W // 2 - 260, 495 + bob * 0.5, scale=1.02 * ease_out_back(local_t / 0.7))
        paste_sprite(canvas, a.char_open, W // 2 + 240, 520 + bob, scale=0.94 * ease_out_back((local_t - 0.3) / 0.7))

        if local_t > 2.0:
            po = ease_out_back((local_t - 2.0) / 0.65)
            bx_w = int(595 * po)
            if bx_w > 60:
                draw_rounded_card(
                    draw, W // 2 - bx_w, 742, W // 2 + bx_w, 852,
                    fill=(229, 40, 40, 250), outline=(255, 255, 255, 255), radius=32
                )
                if po > 0.72:
                    draw.text(
                        (W // 2, 797),
                        "OBUNA BO‘LING  •  IQTISODIYOT SIRLARINI OCHAMIZ!",
                        font=a.f_label,
                        fill=(255, 255, 255, 255),
                        anchor="mm",
                    )

    # Smooth scene fade-in / fade-out (first 0.18s & last 0.18s)
    if local_t < 0.18:
        fade_a = int(255 * (1.0 - local_t / 0.18) * 0.45)
        overlay = Image.new("RGBA", (W, H), (18, 18, 22, fade_a))
        canvas = Image.alpha_composite(canvas, overlay)
    elif scene_dur - local_t < 0.18:
        fade_a = int(255 * (1.0 - (scene_dur - local_t) / 0.18) * 0.45)
        overlay = Image.new("RGBA", (W, H), (18, 18, 22, fade_a))
        canvas = Image.alpha_composite(canvas, overlay)

    draw_chrome_and_subtitles(
        canvas, a, section, subtitle, global_t, total_dur, local_t, scene_dur, dark_bg=is_dark
    )
    return canvas


def generate_youtube_thumbnail(a: Assets, out_path: str):
    """Generates a pure PsychLoop-style high-CTR YouTube thumbnail in Uzbek."""
    thumb = a.bg_dark.copy()
    draw = ImageDraw.Draw(thumb, "RGBA")
    draw_two_tone_headline(
        draw,
        [("NEGA PULINGIZ ", (255, 255, 255)), ("QADRSIZLANMOQDA?", (229, 40, 40))],
        ImageFont.truetype(FONT_EXTRABOLD, 78),
        85,
        progress=1.0,
        dark_bg=True,
    )
    paste_sprite(thumb, a.bill_100k, 430, 520, scale=1.28)
    paste_sprite(thumb, a.down_arrow_blue, 430, 775, scale=0.95)
    paste_sprite(thumb, a.char_shocked, 960, 645, scale=1.22)
    paste_sprite(thumb, a.tag_12k, 1490, 495, scale=1.28)
    paste_sprite(thumb, a.up_arrow_red, 1490, 755, scale=0.95)
    thumb.convert("RGB").save(out_path, quality=95)
    print("Saved PsychLoop-style thumbnail:", out_path)


def main():
    with open("build_assets/timeline.json", "r", encoding="utf-8") as f:
        tl = json.load(f)

    total_dur = tl["total_duration"]
    scenes = tl["scenes"]
    total_frames = int(math.ceil(total_dur * FPS))

    os.makedirs("videos", exist_ok=True)
    os.makedirs("/tmp/previews", exist_ok=True)

    assets = Assets()
    generate_youtube_thumbnail(assets, "videos/Economics_Unlocked_2_Thumbnail.jpg")

    out_mp4 = "videos/Economics_Unlocked_2_Inflyatsiya_Uzbek.mp4"
    audio_wav = "build_assets/audio/master_uzbek.wav"
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()

    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{W}x{H}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", audio_wav,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        out_mp4,
    ]

    print(f"Rendering {total_frames} frames ({total_dur:.2f}s @ {FPS}fps, 1920x1080) -> {out_mp4}")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    sc_idx = 0
    saved_previews = set()

    for f_idx in range(total_frames):
        t = f_idx / FPS
        while sc_idx < len(scenes) - 1 and t >= scenes[sc_idx]["end"]:
            sc_idx += 1
        sc = scenes[sc_idx]
        local_t = max(0.0, t - sc["start"])

        frame_rgba = render_scene_frame(
            sc["id"],
            local_t,
            sc["duration"],
            t,
            total_dur,
            sc["section"],
            sc["text_display"],
            assets,
        )
        frame_rgb = frame_rgba.convert("RGB")

        # Save mid-scene QA preview frame for visual inspection
        if sc["id"] not in saved_previews and local_t >= min(sc["duration"] * 0.72, 9.5):
            frame_rgb.save(f"/tmp/previews/{sc['id']}.jpg", quality=88)
            saved_previews.add(sc["id"])

        proc.stdin.write(frame_rgb.tobytes())

        if f_idx % (FPS * 15) == 0 or f_idx == total_frames - 1:
            pct = 100.0 * (f_idx + 1) / total_frames
            print(f"  Progress: {f_idx+1:4d}/{total_frames} frames ({pct:5.1f}%) — scene {sc['id']}")

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="replace")
    ret = proc.wait()
    if ret != 0:
        print("FFmpeg error:", stderr_out[-2000:])
        sys.exit(ret)

    size_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"\nSUCCESS! Video rendered: {out_mp4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
