#!/usr/bin/env python3
"""
PsychLoop-Style Hand-Drawn 2D Vector Sprite & Scene Library
for ECONOMICS UNLOCKED — Episode 2: Inflyatsiya nima va nega narxlar oshib boradi?

Style characteristics modeled after @PsychLoopTV (https://youtu.be/fnuokO-jw-8):
- Minimalist bald white-headed character with bold black ink outlines (~6.5px),
  expressive eyebrows/mouths, colored shirt/jacket, dark trousers, soft cel-shading.
- Muted grey secondary characters for contrast.
- Bold condensed/geometric sans-serif titles in #18181B with punchy #E52828 red keywords.
- Warm off-white / dark spotlight backgrounds, clean props (money notes, grocery cart,
  price tags, factory, central bank, scales, charts).
"""
import io
import math
import textwrap
import resvg_py
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/tmp/fonts"
FONT_EXTRABOLD = "/tmp/fonts/Montserrat-ExtraBold.ttf"
FONT_BOLD = "/tmp/fonts/Montserrat-Bold.ttf"
FONT_SEMIBOLD = "/tmp/fonts/Montserrat-SemiBold.ttf"
FONT_MEDIUM = "/tmp/fonts/Montserrat-Medium.ttf"


def render_svg_rgba(svg_body: str, w: int, h: int) -> Image.Image:
    full_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
    <defs>
      <filter id="drop" x="-15%" y="-15%" width="135%" height="135%">
        <feDropShadow dx="3" dy="6" stdDeviation="4" flood-color="#111111" flood-opacity="0.14"/>
      </filter>
      <filter id="glow_gold" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="24" result="blur"/>
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    {svg_body}
    </svg>'''
    png_bytes = resvg_py.svg_to_bytes(svg_string=full_svg, font_dirs=[FONT_DIR])
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def svg_character(
    mood: str = "happy",
    shirt: str = "#3B82F6",
    jacket: str = "",
    skin: str = "#FFFFFF",
    pose: str = "stand",
    facing: int = 1,
) -> Image.Image:
    """
    Renders a 440x560 PsychLoop-style minimalist character sprite.
    mood: 'happy', 'shocked', 'confused', 'worried', 'confident', 'calm', 'sad_grey'
    pose: 'stand', 'point_right', 'shrug', 'hold_up', 'arms_open', 'chin_think'
    """
    if mood == "sad_grey":
        skin = "#B8BDC6"
        shirt = "#7A818E"

    # Eyes & Eyebrows & Mouth
    if mood == "happy":
        eyes = '''
          <circle cx="-23" cy="-148" r="8.5" fill="#18181B"/>
          <circle cx="25" cy="-148" r="8.5" fill="#18181B"/>
          <path d="M -36 -168 Q -23 -176 -10 -168" fill="none" stroke="#18181B" stroke-width="5.5" stroke-linecap="round"/>
          <path d="M 12 -168 Q 25 -176 38 -168" fill="none" stroke="#18181B" stroke-width="5.5" stroke-linecap="round"/>
          <path d="M -22 -116 Q 2 -98 24 -116" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
        '''
    elif mood == "confident":
        eyes = '''
          <circle cx="-22" cy="-148" r="8.5" fill="#18181B"/>
          <circle cx="26" cy="-148" r="8.5" fill="#18181B"/>
          <path d="M -36 -166 L -9 -162" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M 12 -166 Q 26 -175 39 -165" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M -18 -115 Q 5 -100 26 -118" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
        '''
    elif mood == "calm":
        eyes = '''
          <path d="M -33 -146 Q -22 -138 -11 -146" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M 14 -146 Q 25 -138 36 -146" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M -34 -168 Q -22 -174 -10 -168" fill="none" stroke="#18181B" stroke-width="5" stroke-linecap="round"/>
          <path d="M 13 -168 Q 25 -174 37 -168" fill="none" stroke="#18181B" stroke-width="5" stroke-linecap="round"/>
          <path d="M -18 -115 Q 1 -102 20 -115" fill="none" stroke="#18181B" stroke-width="5.5" stroke-linecap="round"/>
        '''
    elif mood == "shocked":
        eyes = '''
          <circle cx="-23" cy="-150" r="10.5" fill="#18181B"/>
          <circle cx="-20" cy="-153" r="3" fill="#FFFFFF"/>
          <circle cx="25" cy="-150" r="10.5" fill="#18181B"/>
          <circle cx="28" cy="-153" r="3" fill="#FFFFFF"/>
          <path d="M -38 -176 Q -23 -188 -8 -175" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M 10 -175 Q 25 -188 40 -176" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <ellipse cx="2" cy="-112" rx="16" ry="21" fill="#18181B"/>
          <path d="M -9 -101 Q 2 -95 13 -101 Q 8 -92 -8 -93 Z" fill="#E52828"/>
          <!-- Sweat drop -->
          <path d="M -58 -170 Q -66 -152 -58 -145 Q -50 -152 -58 -170 Z" fill="#60A5FA" stroke="#18181B" stroke-width="3.5"/>
        '''
    elif mood == "confused":
        eyes = '''
          <circle cx="-22" cy="-148" r="8.5" fill="#18181B"/>
          <circle cx="25" cy="-148" r="8.5" fill="#18181B"/>
          <path d="M -37 -164 L -9 -170" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M 11 -175 Q 25 -184 39 -172" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
          <path d="M -18 -112 Q -4 -120 18 -108" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
        '''
    else:  # worried / sad_grey
        eyes = '''
          <circle cx="-22" cy="-146" r="8" fill="#18181B"/>
          <circle cx="24" cy="-146" r="8" fill="#18181B"/>
          <path d="M -37 -162 Q -22 -170 -10 -174" fill="none" stroke="#18181B" stroke-width="5.5" stroke-linecap="round"/>
          <path d="M 11 -174 Q 24 -170 38 -162" fill="none" stroke="#18181B" stroke-width="5.5" stroke-linecap="round"/>
          <path d="M -20 -106 Q 1 -122 22 -106" fill="none" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>
        '''

    # Arms based on pose
    if pose == "point_right":
        arms = f'''
          <path d="M -46 -58 Q -78 -10 -70 48" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M -46 -58 Q -78 -10 -70 48" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="-70" cy="54" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
          <path d="M 46 -58 Q 105 -65 148 -95" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M 46 -58 Q 105 -65 148 -95" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="154" cy="-98" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
        '''
    elif pose == "shrug":
        arms = f'''
          <path d="M -46 -56 Q -95 -30 -118 -78" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M -46 -56 Q -95 -30 -118 -78" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="-122" cy="-84" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
          <path d="M 46 -56 Q 95 -30 118 -78" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M 46 -56 Q 95 -30 118 -78" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="122" cy="-84" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
        '''
    elif pose == "arms_open":
        arms = f'''
          <path d="M -46 -56 Q -102 -12 -136 22" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M -46 -56 Q -102 -12 -136 22" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="-142" cy="26" r="15" fill="{skin}" stroke="#18181B" stroke-width="6"/>
          <path d="M 46 -56 Q 102 -12 136 22" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M 46 -56 Q 102 -12 136 22" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="142" cy="26" r="15" fill="{skin}" stroke="#18181B" stroke-width="6"/>
        '''
    elif pose == "hold_up":
        arms = f'''
          <path d="M -46 -58 Q -95 -105 -82 -162" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M -46 -58 Q -95 -105 -82 -162" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="-80" cy="-168" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
          <path d="M 46 -58 Q 95 -105 82 -162" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M 46 -58 Q 95 -105 82 -162" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="80" cy="-168" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
        '''
    else:  # stand
        arms = f'''
          <path d="M -46 -58 Q -74 -2 -66 56" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M -46 -58 Q -74 -2 -66 56" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="-66" cy="62" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
          <path d="M 46 -58 Q 74 -2 66 56" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
          <path d="M 46 -58 Q 74 -2 66 56" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>
          <circle cx="66" cy="62" r="14" fill="{skin}" stroke="#18181B" stroke-width="6"/>
        '''

    jacket_svg = ""
    if jacket:
        jacket_svg = f'''
          <path d="M -52 -68 L -20 -68 L -24 68 L -58 68 Z" fill="{jacket}" stroke="#18181B" stroke-width="6" stroke-linejoin="round"/>
          <path d="M 20 -68 L 52 -68 L 58 68 L 24 68 Z" fill="{jacket}" stroke="#18181B" stroke-width="6" stroke-linejoin="round"/>
        '''

    scale_x = facing
    body = f'''
    <g transform="translate(220, 310) scale({scale_x}, 1)" filter="url(#drop)">
      <!-- Ground shadow -->
      <ellipse cx="0" cy="208" rx="76" ry="15" fill="#000000" fill-opacity="0.13"/>
      <!-- Legs -->
      <path d="M -36 62 L -42 188 L -12 188 L -8 82 L 8 82 L 12 188 L 42 188 L 36 62 Z"
            fill="#374151" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <!-- Shoes -->
      <ellipse cx="-32" cy="194" rx="26" ry="12" fill="#1F2937" stroke="#18181B" stroke-width="6"/>
      <ellipse cx="32" cy="194" rx="26" ry="12" fill="#1F2937" stroke="#18181B" stroke-width="6"/>
      <!-- Arms behind torso -->
      {arms}
      <!-- Torso / Shirt -->
      <path d="M -46 -68 Q 0 -76 46 -68 L 55 68 L -55 68 Z"
            fill="{shirt}" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <!-- Subtle cel-shading on shirt -->
      <path d="M -46 -68 L -26 -68 L -34 68 L -55 68 Z" fill="#000000" fill-opacity="0.10"/>
      {jacket_svg}
      <!-- Neck -->
      <rect x="-15" y="-88" width="30" height="26" rx="8" fill="{skin}" stroke="#18181B" stroke-width="6"/>
      <!-- Head (PsychLoop signature smooth round head) -->
      <circle cx="0" cy="-145" r="68" fill="{skin}" stroke="#18181B" stroke-width="6.8"/>
      <!-- Subtle head shading -->
      <path d="M -48 -193 A 68 68 0 0 0 -46 -95 A 58 64 0 0 1 -48 -193 Z" fill="#000000" fill-opacity="0.07"/>
      <!-- Ears -->
      <circle cx="-68" cy="-142" r="13" fill="{skin}" stroke="#18181B" stroke-width="6"/>
      <circle cx="68" cy="-142" r="13" fill="{skin}" stroke="#18181B" stroke-width="6"/>
      {eyes}
    </g>
    '''
    return render_svg_rgba(body, 440, 560)


def svg_prop_money_bill(label: str = "100 000 SO‘M", w: int = 340, h: int = 180, color: str = "#22C55E") -> Image.Image:
    svg = f'''
    <g transform="translate(20, 20)" filter="url(#drop)">
      <rect x="0" y="0" width="{w-40}" height="{h-40}" rx="18" fill="{color}" stroke="#18181B" stroke-width="6.5"/>
      <rect x="16" y="16" width="{w-72}" height="{h-72}" rx="10" fill="none" stroke="#14532D" stroke-width="3.5" stroke-dasharray="10 6"/>
      <circle cx="{(w-40)//2}" cy="{(h-40)//2}" r="36" fill="#DCFCE7" stroke="#18181B" stroke-width="5"/>
      <text x="{(w-40)//2}" y="{(h-40)//2 + 11}" font-family="Montserrat" font-weight="800" font-size="26" text-anchor="middle" fill="#14532D">UZS</text>
      <rect x="24" y="{h-74}" width="{w-88}" height="28" rx="8" fill="#14532D"/>
      <text x="{(w-40)//2}" y="{h-54}" font-family="Montserrat" font-weight="800" font-size="17" text-anchor="middle" fill="#FFFFFF">{label}</text>
    </g>'''
    return render_svg_rgba(svg, w, h)


def svg_prop_price_tag(price_text: str, bg_color: str = "#FACC15", text_color: str = "#18181B") -> Image.Image:
    svg = f'''
    <g transform="translate(20, 20)" filter="url(#drop)">
      <path d="M 35 10 L 275 10 Q 295 10 295 30 L 295 110 Q 295 130 275 130 L 35 130 L 5 70 Z"
            fill="{bg_color}" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <circle cx="42" cy="70" r="11" fill="#FAF8F3" stroke="#18181B" stroke-width="5"/>
      <text x="168" y="83" font-family="Montserrat" font-weight="800" font-size="34" text-anchor="middle" fill="{text_color}">{price_text}</text>
    </g>'''
    return render_svg_rgba(svg, 330, 170)


def svg_prop_grocery_bag(fullness: str = "full") -> Image.Image:
    """Grocery basket/bag: 'full' (many items) or 'sparse' (almost empty)."""
    items = ""
    if fullness == "full":
        items = '''
          <!-- Bread baguette -->
          <rect x="65" y="25" width="42" height="110" rx="20" transform="rotate(-12 86 80)" fill="#F59E0B" stroke="#18181B" stroke-width="6"/>
          <!-- Milk carton -->
          <rect x="115" y="32" width="58" height="95" rx="8" fill="#60A5FA" stroke="#18181B" stroke-width="6"/>
          <polygon points="115,32 144,10 173,32" fill="#93C5FD" stroke="#18181B" stroke-width="6" stroke-linejoin="round"/>
          <!-- Apple & Greens -->
          <circle cx="198" cy="78" r="28" fill="#EF4444" stroke="#18181B" stroke-width="6"/>
          <path d="M 198 50 Q 208 32 220 40" fill="none" stroke="#16A34A" stroke-width="6" stroke-linecap="round"/>
          <circle cx="95" cy="88" r="25" fill="#22C55E" stroke="#18181B" stroke-width="6"/>
          <!-- Cheese / Oil -->
          <rect x="148" y="62" width="46" height="65" rx="10" fill="#FDE047" stroke="#18181B" stroke-width="6"/>
        '''
    else:
        items = '''
          <!-- Single small bread -->
          <rect x="118" y="66" width="44" height="75" rx="18" transform="rotate(8 140 100)" fill="#F59E0B" stroke="#18181B" stroke-width="6"/>
        '''

    svg = f'''
    <g transform="translate(20, 15)" filter="url(#drop)">
      {items}
      <!-- Paper grocery bag -->
      <path d="M 45 95 L 235 95 L 222 275 Q 220 290 205 290 L 75 290 Q 60 290 58 275 Z"
            fill="#D9A066" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <path d="M 45 95 L 82 95 L 88 290 L 75 290 Q 60 290 58 275 Z" fill="#000000" fill-opacity="0.10"/>
      <!-- Handles -->
      <path d="M 95 95 Q 95 52 140 52 Q 185 52 185 95" fill="none" stroke="#18181B" stroke-width="6.5"/>
    </g>'''
    return render_svg_rgba(svg, 320, 330)


def svg_prop_coffee_bread() -> Image.Image:
    """Everyday product (fresh loaf of bread + milk/coffee) that stays identical."""
    svg = '''
    <g transform="translate(25, 25)" filter="url(#drop)">
      <!-- Fresh Golden Bread Loaf -->
      <path d="M 35 135 Q 20 75 80 65 L 180 65 Q 240 75 225 135 L 215 195 Q 212 210 195 210 L 65 210 Q 48 210 45 195 Z"
            fill="#F59E0B" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <path d="M 65 135 L 195 135 L 188 206 L 72 206 Z" fill="#FBBF24"/>
      <path d="M 90 82 Q 102 102 95 120" fill="none" stroke="#92400E" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M 130 80 Q 142 100 135 118" fill="none" stroke="#92400E" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M 170 82 Q 182 102 175 120" fill="none" stroke="#92400E" stroke-width="5.5" stroke-linecap="round"/>
    </g>'''
    return render_svg_rgba(svg, 300, 260)


def svg_prop_factory() -> Image.Image:
    svg = '''
    <g transform="translate(25, 25)" filter="url(#drop)">
      <!-- Smoke puffs -->
      <circle cx="95" cy="35" r="22" fill="#D1D5DB" stroke="#18181B" stroke-width="5"/>
      <circle cx="128" cy="22" r="28" fill="#E5E7EB" stroke="#18181B" stroke-width="5"/>
      <circle cx="205" cy="40" r="20" fill="#D1D5DB" stroke="#18181B" stroke-width="5"/>
      <!-- Chimneys -->
      <rect x="72" y="62" width="42" height="95" fill="#9CA3AF" stroke="#18181B" stroke-width="6.5"/>
      <rect x="182" y="72" width="42" height="85" fill="#9CA3AF" stroke="#18181B" stroke-width="6.5"/>
      <rect x="68" y="58" width="50" height="16" rx="4" fill="#EF4444" stroke="#18181B" stroke-width="5.5"/>
      <rect x="178" y="68" width="50" height="16" rx="4" fill="#EF4444" stroke="#18181B" stroke-width="5.5"/>
      <!-- Sawtooth factory roof & building -->
      <polygon points="30,155 115,112 115,155 200,112 200,155 285,112 285,285 30,285"
               fill="#F3F4F6" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <!-- Windows -->
      <rect x="58" y="185" width="46" height="42" rx="6" fill="#FDE047" stroke="#18181B" stroke-width="5.5"/>
      <rect x="128" y="185" width="46" height="42" rx="6" fill="#FDE047" stroke="#18181B" stroke-width="5.5"/>
      <rect x="198" y="185" width="58" height="98" rx="6" fill="#4B5563" stroke="#18181B" stroke-width="6"/>
    </g>'''
    return render_svg_rgba(svg, 340, 330)


def svg_prop_central_bank() -> Image.Image:
    svg = '''
    <g transform="translate(25, 20)" filter="url(#drop)">
      <!-- Pediment roof -->
      <polygon points="20,115 190,25 360,115" fill="#E2E8F0" stroke="#18181B" stroke-width="6.5" stroke-linejoin="round"/>
      <polygon points="52,106 190,44 328,106" fill="#CBD5E1" stroke="#18181B" stroke-width="4.5" stroke-linejoin="round"/>
      <rect x="30" y="115" width="320" height="24" rx="4" fill="#F8FAFC" stroke="#18181B" stroke-width="6"/>
      <!-- Pillars -->
      <rect x="48" y="139" width="28" height="135" fill="#F1F5F9" stroke="#18181B" stroke-width="6"/>
      <rect x="112" y="139" width="28" height="135" fill="#F1F5F9" stroke="#18181B" stroke-width="6"/>
      <rect x="240" y="139" width="28" height="135" fill="#F1F5F9" stroke="#18181B" stroke-width="6"/>
      <rect x="304" y="139" width="28" height="135" fill="#F1F5F9" stroke="#18181B" stroke-width="6"/>
      <!-- Bank Vault / Door -->
      <rect x="155" y="158" width="70" height="116" rx="10" fill="#3B82F6" stroke="#18181B" stroke-width="6"/>
      <circle cx="190" cy="212" r="20" fill="#FACC15" stroke="#18181B" stroke-width="5.5"/>
      <!-- Base steps -->
      <rect x="20" y="274" width="340" height="22" rx="4" fill="#E2E8F0" stroke="#18181B" stroke-width="6"/>
      <rect x="8" y="296" width="364" height="22" rx="4" fill="#CBD5E1" stroke="#18181B" stroke-width="6"/>
      <!-- Sign -->
      <rect x="95" y="88" width="190" height="30" rx="6" fill="#1E293B" stroke="#18181B" stroke-width="4"/>
      <text x="190" y="109" font-family="Montserrat" font-weight="800" font-size="16" text-anchor="middle" fill="#FACC15">MARKAZIY BANK</text>
    </g>'''
    return render_svg_rgba(svg, 430, 350)


def svg_prop_lock_logo(unlocked: bool = True) -> Image.Image:
    shackle = (
        '<path d="M 105 125 L 105 72 A 55 55 0 0 1 215 65" fill="none" stroke="#FACC15" stroke-width="22" stroke-linecap="round"/>'
        '<path d="M 105 125 L 105 72 A 55 55 0 0 1 215 65" fill="none" stroke="#18181B" stroke-width="6.5" stroke-linecap="round"/>'
        if unlocked else
        '<path d="M 105 125 L 105 78 A 55 55 0 0 1 215 78 L 215 125" fill="none" stroke="#18181B" stroke-width="24" stroke-linecap="round"/>'
        '<path d="M 105 125 L 105 78 A 55 55 0 0 1 215 78 L 215 125" fill="none" stroke="#94A3B8" stroke-width="14" stroke-linecap="round"/>'
    )
    svg = f'''
    <g transform="translate(10, 10)" filter="url(#drop)">
      {shackle}
      <rect x="68" y="120" width="184" height="150" rx="28" fill="#E52828" stroke="#18181B" stroke-width="7"/>
      <rect x="68" y="120" width="52" height="150" rx="24" fill="#000000" fill-opacity="0.14"/>
      <circle cx="160" cy="182" r="22" fill="#FAF8F3" stroke="#18181B" stroke-width="6"/>
      <polygon points="150,196 170,196 176,236 144,236" fill="#FAF8F3" stroke="#18181B" stroke-width="6" stroke-linejoin="round"/>
    </g>'''
    return render_svg_rgba(svg, 340, 310)


def svg_card_badge(icon_type: str, title: str, subtitle: str, accent: str = "#E52828") -> Image.Image:
    """Clean hand-drawn style concept card (380x250) for multi-factor scenes."""
    icons = {
        "energy": '<polygon points="195,32 168,78 192,78 182,115 218,66 194,66" fill="#FACC15" stroke="#18181B" stroke-width="5" stroke-linejoin="round"/>',
        "transport": '<rect x="148" y="54" width="68" height="42" rx="8" fill="#3B82F6" stroke="#18181B" stroke-width="5"/><polygon points="216,66 238,66 246,82 246,96 216,96" fill="#93C5FD" stroke="#18181B" stroke-width="5"/><circle cx="168" cy="100" r="12" fill="#1F2937" stroke="#18181B" stroke-width="4"/><circle cx="226" cy="100" r="12" fill="#1F2937" stroke="#18181B" stroke-width="4"/>',
        "materials": '<polygon points="160,98 182,48 212,48 232,98" fill="#A855F7" stroke="#18181B" stroke-width="5" stroke-linejoin="round"/><circle cx="172" cy="98" r="12" fill="#F97316" stroke="#18181B" stroke-width="4"/>',
        "food": '<circle cx="190" cy="74" r="28" fill="#EF4444" stroke="#18181B" stroke-width="5.5"/><path d="M 190 46 Q 204 28 216 38" fill="none" stroke="#16A34A" stroke-width="5.5" stroke-linecap="round"/>',
        "clothes": '<polygon points="165,45 182,45 190,56 198,45 215,45 236,64 224,82 212,74 212,108 168,108 168,74 156,82 144,64" fill="#3B82F6" stroke="#18181B" stroke-width="5" stroke-linejoin="round"/>',
        "services": '<rect x="158" y="44" width="64" height="62" rx="10" fill="#10B981" stroke="#18181B" stroke-width="5.5"/><path d="M 174 75 L 186 87 L 208 62" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
        "rate": '<circle cx="174" cy="58" r="11" fill="#FACC15" stroke="#18181B" stroke-width="5"/><circle cx="208" cy="92" r="11" fill="#FACC15" stroke="#18181B" stroke-width="5"/><line x1="212" y1="50" x2="170" y2="100" stroke="#18181B" stroke-width="6" stroke-linecap="round"/>',
        "competition": '<circle cx="172" cy="68" r="20" fill="#3B82F6" stroke="#18181B" stroke-width="5"/><circle cx="208" cy="68" r="20" fill="#22C55E" stroke="#18181B" stroke-width="5"/>',
        "supply": '<rect x="156" y="64" width="34" height="34" rx="5" fill="#F59E0B" stroke="#18181B" stroke-width="5"/><rect x="192" y="64" width="34" height="34" rx="5" fill="#F59E0B" stroke="#18181B" stroke-width="5"/><rect x="174" y="34" width="34" height="34" rx="5" fill="#FBBF24" stroke="#18181B" stroke-width="5"/>',
    }
    ic = icons.get(icon_type, icons["energy"])
    svg = f'''
    <g transform="translate(15, 15)" filter="url(#drop)">
      <rect x="0" y="0" width="350" height="220" rx="24" fill="#FFFFFF" stroke="#18181B" stroke-width="6"/>
      <rect x="0" y="0" width="350" height="16" rx="8" fill="{accent}"/>
      <g transform="translate(-15, 6)">{ic}</g>
      <text x="175" y="152" font-family="Montserrat" font-weight="800" font-size="24" text-anchor="middle" fill="#18181B">{title}</text>
      <text x="175" y="186" font-family="Montserrat" font-weight="600" font-size="18" text-anchor="middle" fill="#52525B">{subtitle}</text>
    </g>'''
    return render_svg_rgba(svg, 380, 250)


if __name__ == "__main__":
    # Quick smoke test of sprite rendering
    c = svg_character("shocked", shirt="#3B82F6", pose="shrug")
    b = svg_prop_central_bank()
    print("Sprites OK:", c.size, b.size)
