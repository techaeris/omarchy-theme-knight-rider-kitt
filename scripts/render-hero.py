#!/usr/bin/env python3
"""Render the official 1920x1080 hero banner (`assets/hero.webp`) and 15-plate
editorial wallpaper gallery grid (`screenshots/09-wallpapers-15x4k.webp`) for
Knight Rider — K.I.T.T. (`knight-rider-kitt`), matching the Techaeris Omarchy
full-suite theme hub design language (`Middle Earth — The Darkened Realm`,
`Eroded Dreamscapes`, `OmarchyXP - Retro Series`, `OmarchyOSX Snow Leopard`).

Uses:
  - Foundation OLED palette (#000000 True Void, #0A0607 Carbon Dash,
    #261012 Smoked Ruby, #E50914 Scanner Red, #FF2A2A Laser Crimson,
    #D97706 Dash Amber, #22C55E Telemetry Green, #E5E5E5 Console Silver)
  - Iconic K.I.T.T. Scanner Macro medallion & Obsidian Mist backdrop
  - Real live DP-5 desktop (with Quickshell active wallpaper dashboard) &
    terminal suite screenshots (left & right feature cards)
  - Required lockup: `KNIGHT RIDER — K.I.T.T.` / `FOUNDATION OLED EDITION` /
    `ACTIVE WALLPAPER SUITE BY TECHAERIS`

Run:
  uv run --with pillow python3 scripts/render-hero.py
"""

from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_HERO = REPO_ROOT / "assets" / "hero.webp"
OUT_GRID = REPO_ROOT / "screenshots" / "09-wallpapers-15x4k.webp"

MEDALLION_CANDIDATES = [
    REPO_ROOT / "backgrounds" / "raw" / "gen-13-scanner-macro.jpg",
    REPO_ROOT / "backgrounds" / "13-kitt-scanner-macro.jpg",
    REPO_ROOT / "backgrounds" / "12-kitt-obsidian-mist.jpg",
]
BACKDROP_CANDIDATES = [
    REPO_ROOT / "backgrounds" / "12-kitt-obsidian-mist.jpg",
    REPO_ROOT / "backgrounds" / "10-kitt-silhouette-laser.jpg",
]
LEFT_SHOT = REPO_ROOT / "screenshots" / "01-desktop-dp5.webp"
RIGHT_SHOT = REPO_ROOT / "screenshots" / "02-terminal-suite-dp5.webp"

PLATES_META = [
    ("01-kitt-studio-void.jpg",      "01 // Studio Void — Emergence  [TOP-RIGHT]"),
    ("02-kitt-crimson-vectors.jpg",  "02 // Crimson Vectors — Velocity Grid  [BOT-RIGHT]"),
    ("03-kitt-turbo-boost.jpg",      "03 // Turbo Boost — Overdrive  [BOT-RIGHT]"),
    ("04-kitt-cyber-city.jpg",       "04 // Midnight Skyline — Pursuit  [BOT-RIGHT]"),
    ("05-kitt-storm-pursuit.jpg",    "05 // Obsidian Storm — Interceptor  [BOT-RIGHT]"),
    ("06-kitt-cockpit-close.jpg",    "06 // Cockpit Telemetry — Voice Box  [BOT-RIGHT]"),
    ("07-kitt-cockpit-console.jpg",  "07 // Command Console — Switch Pods  [TOP-RIGHT]"),
    ("08-kitt-midnight-scanner.jpg", "08 // Midnight Scanner — Silhouette  [BOT-RIGHT]"),
    ("09-kitt-desert-pursuit.jpg",   "09 // Desert Pursuit — Red Horizon  [TOP-RIGHT]"),
    ("10-kitt-silhouette-laser.jpg", "10 // Laser Silhouette — Night Mist  [TOP-RIGHT]"),
    ("11-kitt-midnight-highway.jpg", "11 // Highway Run — Afterburner  [TOP-RIGHT]"),
    ("12-kitt-obsidian-mist.jpg",    "12 // Obsidian Mist — Low Profile  [TOP-RIGHT]"),
    ("13-kitt-scanner-macro.jpg",    "13 // Anamorphic Array — Scanner Macro  [BOT-RIGHT]"),
    ("14-kitt-crimson-canyon.jpg",   "14 // Crimson Canyon — Dusk Watch  [TOP-RIGHT]"),
    ("15-kitt-rain-asphalt.jpg",     "15 // Rain Slick — Underchassis Glow  [TOP-RIGHT]"),
]


def find_source(candidates: list[Path], label: str) -> Path:
    for p in candidates:
        if p.is_file():
            return p
    raise FileNotFoundError(f"Could not locate {label}")


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def fit_cover(im: Image.Image, target_w: int, target_h: int, focus_x: float = 0.5, focus_y: float = 0.5) -> Image.Image:
    iw, ih = im.size
    scale = max(target_w / iw, target_h / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = int(round((nw - target_w) * focus_x))
    y0 = int(round((nh - target_h) * focus_y))
    x0 = max(0, min(nw - target_w, x0))
    y0 = max(0, min(nh - target_h, y0))
    return resized.crop((x0, y0, x0 + target_w, y0 + target_h))


def rounded_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w * 4, h * 4), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], radius=r * 4, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def circle_mask(d_px: int) -> Image.Image:
    m = Image.new("L", (d_px * 4, d_px * 4), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([0, 0, d_px * 4 - 1, d_px * 4 - 1], fill=255)
    return m.resize((d_px, d_px), Image.Resampling.LANCZOS)


def build_svg_overlay(w: int, h: int) -> str:
    cx, cy = w // 2, 372
    r_med = 248

    # Precision orbital tick ring in Foundation OLED quadrants
    ticks_svg = []
    for i in range(60):
        deg = i * 6.0
        rad = math.radians(deg)
        major = (i % 5 == 0)
        r0 = r_med + 9
        r1 = r_med + (23 if major else 15)
        if 225 <= deg < 315:
            col = "#FF2A2A"  # top Laser Crimson
        elif 315 <= deg or deg < 45:
            col = "#E50914"  # right Scanner Red
        elif 45 <= deg < 135:
            col = "#D97706"  # bottom Dash Amber
        else:
            col = "#E5E5E5"  # left Console Silver
        op = "0.94" if major else "0.42"
        sw = "2.2" if major else "1.1"
        x0, y0 = cx + r0 * math.cos(rad), cy + r0 * math.sin(rad)
        x1, y1 = cx + r1 * math.cos(rad), cy + r1 * math.sin(rad)
        ticks_svg.append(
            f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
            f'stroke="{col}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linecap="round"/>'
        )

    # 10-pill Foundation OLED palette swatch strip
    swatches = [
        ("#000000", "#261012"),
        ("#0A0607", "#3D181B"),
        ("#261012", "#542226"),
        ("#7A6F70", "none"),
        ("#8A0308", "none"),
        ("#E50914", "none"),
        ("#FF2A2A", "none"),
        ("#D97706", "none"),
        ("#22C55E", "none"),
        ("#E5E5E5", "none"),
    ]
    sw_w, sw_h, sw_gap = 40, 12, 12
    total_sw = len(swatches) * sw_w + (len(swatches) - 1) * sw_gap
    sw_x0 = (w - total_sw) / 2.0
    sw_y = 906
    swatch_elems = []
    for idx, (fill, stroke) in enumerate(swatches):
        sx = sw_x0 + idx * (sw_w + sw_gap)
        st = f' stroke="{stroke}" stroke-width="1"' if stroke != "none" else ""
        swatch_elems.append(
            f'<rect x="{sx:.1f}" y="{sw_y}" width="{sw_w}" height="{sw_h}" rx="6" fill="{fill}"{st}/>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="silverTitle" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="58%" stop-color="#E5E5E5"/>
      <stop offset="100%" stop-color="#B0A8A9"/>
    </linearGradient>

    <linearGradient id="borderTopGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8A0308" stop-opacity="0.88"/>
      <stop offset="32%" stop-color="#E50914" stop-opacity="0.96"/>
      <stop offset="52%" stop-color="#FF2A2A" stop-opacity="0.96"/>
      <stop offset="78%" stop-color="#D97706" stop-opacity="0.86"/>
      <stop offset="100%" stop-color="#8A0308" stop-opacity="0.88"/>
    </linearGradient>

    <linearGradient id="cardGlass" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0A0607" stop-opacity="0.90"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.96"/>
    </linearGradient>

    <linearGradient id="titleCardGlass" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0A0607" stop-opacity="0.93"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.98"/>
    </linearGradient>

    <linearGradient id="medRing" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FF2A2A"/>
      <stop offset="48%" stop-color="#E50914"/>
      <stop offset="82%" stop-color="#8A0308"/>
      <stop offset="100%" stop-color="#D97706"/>
    </linearGradient>

    <radialGradient id="medGlow" cx="50%" cy="50%" r="50%">
      <stop offset="46%" stop-color="#E50914" stop-opacity="0.34"/>
      <stop offset="74%" stop-color="#8A0308" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>

    <filter id="textDrop" x="-10%" y="-20%" width="130%" height="150%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>
  </defs>

  <!-- Subtle diagonal corner ribbons matching Techaeris Omarchy hub -->
  <g>
    <polygon points="0,0 132,0 0,132" fill="#000000" fill-opacity="0.85"/>
    <line x1="0" y1="112" x2="112" y2="0" stroke="#FF2A2A" stroke-width="5"/>
    <line x1="0" y1="124" x2="124" y2="0" stroke="#E50914" stroke-width="4"/>
    <line x1="0" y1="134" x2="134" y2="0" stroke="#D97706" stroke-width="3"/>

    <polygon points="1920,1080 1788,1080 1920,948" fill="#000000" fill-opacity="0.85"/>
    <line x1="1786" y1="1080" x2="1920" y2="946" stroke="#D97706" stroke-width="3"/>
    <line x1="1796" y1="1080" x2="1920" y2="956" stroke="#E50914" stroke-width="4"/>
    <line x1="1808" y1="1080" x2="1920" y2="968" stroke="#FF2A2A" stroke-width="5"/>
  </g>

  <!-- Precision Perimeter Frame -->
  <rect x="34" y="34" width="1852" height="1012" rx="10" fill="none" stroke="url(#borderTopGrad)" stroke-width="1.5" stroke-opacity="0.86"/>
  <rect x="780" y="33" width="360" height="3" rx="1.5" fill="#FF2A2A"/>
  <rect x="860" y="1044" width="200" height="3" rx="1.5" fill="#E50914"/>

  <!-- Soft radial aura behind center medallion -->
  <circle cx="{cx}" cy="{cy}" r="{r_med + 138}" fill="url(#medGlow)"/>

  <!-- Horizontal dashed connector lines & scanner diamond markers -->
  <line x1="514" y1="{cy}" x2="{cx - r_med - 36}" y2="{cy}" stroke="#E50914" stroke-opacity="0.52" stroke-width="1.4" stroke-dasharray="4 6"/>
  <polygon points="582,{cy - 6} 588,{cy} 582,{cy + 6} 576,{cy}" fill="#FF2A2A"/>
  <line x1="{cx + r_med + 36}" y1="{cy}" x2="1406" y2="{cy}" stroke="#D97706" stroke-opacity="0.48" stroke-width="1.4" stroke-dasharray="4 6"/>
  <polygon points="1338,{cy - 6} 1344,{cy} 1338,{cy + 6} 1332,{cy}" fill="#D97706"/>

  <!-- Left Frosted Carbon Dash Card (Live Desktop + Quickshell Active Wallpaper HUD) -->
  <g>
    <rect x="116" y="136" width="398" height="472" rx="16" fill="url(#cardGlass)" stroke="#E50914" stroke-opacity="0.48" stroke-width="1.4"/>
    <rect x="192" y="135" width="246" height="3" rx="1.5" fill="#E50914"/>
    <text x="315" y="176" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="13" font-weight="600" letter-spacing="3.0" fill="#7A6F70">ACTIVE WALLPAPER  //  OLED</text>
    <rect x="142" y="200" width="346" height="195" rx="10" fill="none" stroke="#E50914" stroke-opacity="0.68" stroke-width="1.5"/>
    <text x="315" y="458" text-anchor="middle" font-family="Montserrat" font-size="22" font-weight="800" letter-spacing="3.0" fill="#E5E5E5">15 × OLED PLATES</text>
    <text x="315" y="498" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="13" font-weight="600" letter-spacing="2.2" fill="#FF2A2A">16:9  •  21:9  NATIVE</text>
    <text x="315" y="534" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="12" letter-spacing="1.6" fill="#7A6F70">QUICKSHELL LIVE DASHBOARD</text>
    <text x="315" y="566" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="11" letter-spacing="1.8" fill="#D97706">VOICE BOX  •  POWER  •  TELEMETRY</text>
  </g>

  <!-- Right Frosted Carbon Dash Card (Live Terminal, Lockscreens & Cursors) -->
  <g>
    <rect x="1406" y="136" width="398" height="472" rx="16" fill="url(#cardGlass)" stroke="#D97706" stroke-opacity="0.45" stroke-width="1.4"/>
    <rect x="1482" y="135" width="246" height="3" rx="1.5" fill="#D97706"/>
    <text x="1605" y="176" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="13" font-weight="600" letter-spacing="3.0" fill="#7A6F70">FOUNDATION OLED  //  SUITE</text>
    <rect x="1432" y="200" width="346" height="195" rx="10" fill="none" stroke="#D97706" stroke-opacity="0.65" stroke-width="1.5"/>
    <text x="1605" y="458" text-anchor="middle" font-family="Montserrat" font-size="22" font-weight="800" letter-spacing="2.8" fill="#FF2A2A">FULL-SUITE THEME</text>
    <text x="1605" y="498" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="12.5" font-weight="600" letter-spacing="1.8" fill="#22C55E">3 QML LOCKS  •  KITTSCANNER</text>
    <text x="1605" y="534" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="12" letter-spacing="1.6" fill="#7A6F70">WAYBAR  •  MAKO  •  BTOP  •  ROFI</text>
    <text x="1605" y="566" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="11" letter-spacing="1.8" fill="#E50914">FASTFETCH  •  2 SCREENSAVERS</text>
  </g>

  <!-- Center Circular Medallion Precision Ring & Ticks -->
  <g>
    <circle cx="{cx}" cy="{cy}" r="{r_med + 26}" fill="none" stroke="#E50914" stroke-opacity="0.28" stroke-width="1.2"/>
    {''.join(ticks_svg)}
    <circle cx="{cx}" cy="{cy}" r="{r_med + 3}" fill="none" stroke="url(#medRing)" stroke-width="4.5"/>
    <circle cx="{cx}" cy="{cy}" r="{r_med}" fill="none" stroke="#E5E5E5" stroke-opacity="0.40" stroke-width="1.2"/>
    <text x="{cx}" y="{cy + r_med + 58}" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="13" font-weight="600" letter-spacing="3.6" fill="#E5E5E5">KNIGHT INDUSTRIES TWO THOUSAND  //  OMARCHY 4.6+</text>
  </g>

  <!-- Bottom Frosted Carbon Dash Title & Palette Card -->
  <g>
    <rect x="202" y="724" width="1516" height="264" rx="18" fill="url(#titleCardGlass)" stroke="#261012" stroke-width="1.5"/>
    <rect x="290" y="723" width="335" height="3" rx="1.5" fill="#8A0308"/>
    <rect x="625" y="723" width="335" height="3" rx="1.5" fill="#E50914"/>
    <rect x="960" y="723" width="335" height="3" rx="1.5" fill="#FF2A2A"/>
    <rect x="1295" y="723" width="335" height="3" rx="1.5" fill="#D97706"/>

    <!-- Top-left Scanner Bar Accent & Top-right Contrast Spec -->
    <rect x="236" y="747" width="4" height="18" rx="1" fill="#E50914"/>
    <text x="252" y="760" text-anchor="start" font-family="JetBrainsMono Nerd Font" font-size="11.5" font-weight="600" letter-spacing="2.4" fill="#E50914">TRUE #000000 OLED  •  15 PLATES</text>
    <text x="1678" y="760" text-anchor="end" font-family="JetBrainsMono Nerd Font" font-size="11.5" letter-spacing="2.4" fill="#7A6F70">WCAG AAA  16.7:1</text>

    <!-- Title Lockup: KNIGHT RIDER — K.I.T.T. // FOUNDATION OLED EDITION -->
    <g filter="url(#textDrop)" opacity="0.86" transform="translate(2, 3)">
      <text x="{cx}" y="820" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="52" letter-spacing="4.0" fill="#000000"><tspan>KNIGHT RIDER — K.I.T.T.</tspan><tspan dx="18" font-family="JetBrainsMono Nerd Font" font-weight="700" font-size="34">//</tspan><tspan dx="18" font-family="JetBrainsMono Nerd Font" font-weight="700" font-size="25" letter-spacing="3.8">FOUNDATION OLED EDITION</tspan></text>
    </g>

    <text x="{cx}" y="820" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="52" letter-spacing="4.0"><tspan fill="url(#silverTitle)">KNIGHT RIDER — K.I.T.T.</tspan><tspan dx="18" font-family="JetBrainsMono Nerd Font" font-weight="700" font-size="34" fill="#E50914">//</tspan><tspan dx="18" font-family="JetBrainsMono Nerd Font" font-weight="700" font-size="25" letter-spacing="3.8" fill="#FF2A2A">FOUNDATION OLED EDITION</tspan></text>

    <!-- Required Credit Line -->
    <text x="{cx}" y="874" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="14.5" font-weight="600" letter-spacing="3.4"><tspan fill="#D97706" font-weight="700">ACTIVE WALLPAPER SUITE BY</tspan><tspan dx="10" fill="#E5E5E5" font-weight="700">TECHAERIS</tspan></text>

    <!-- 10-Pill Palette Swatch Strip -->
    {''.join(swatch_elems)}

    <!-- Palette Hex Summary Strip -->
    <text x="{cx}" y="956" text-anchor="middle" font-family="JetBrainsMono Nerd Font" font-size="12.5" letter-spacing="2.3" fill="#E5E5E5" fill-opacity="0.90">VOID #000000  •  DASH #0A0607  •  SCANNER #E50914  •  LASER #FF2A2A  •  AMBER #D97706  •  SILVER #E5E5E5</text>
  </g>

  <!-- Signature Bottom-Right Credit -->
  <text x="1770" y="1028" text-anchor="end" font-family="JetBrainsMono Nerd Font" font-size="14" letter-spacing="2.4"><tspan fill="#7A6F70">built by</tspan><tspan dx="9" fill="#E5E5E5" font-weight="700">TECHAERIS</tspan></text>
</svg>
"""


def render_hero() -> None:
    W, H = 1920, 1080
    med_src = find_source(MEDALLION_CANDIDATES, "13-kitt-scanner-macro.jpg")
    bg_src = find_source(BACKDROP_CANDIDATES, "12-kitt-obsidian-mist.jpg")

    with Image.open(bg_src) as im:
        backdrop_rgb = im.convert("RGB")
    with Image.open(med_src) as im:
        medallion_rgb = im.convert("RGB")

    # 1. Atmospheric True Void OLED backdrop blended with softly blurred K.I.T.T. art
    bg_blur = fit_cover(backdrop_rgb, W, H, focus_x=0.62, focus_y=0.52).filter(ImageFilter.GaussianBlur(radius=46))
    void_wash = Image.new("RGBA", (W, H), (4, 2, 2, 224))
    canvas = Image.alpha_composite(bg_blur.convert("RGBA"), void_wash)

    # 2. Composite Center Circular K.I.T.T. Scanner Medallion
    cx, cy, r_med = W // 2, 372, 248
    med_size = r_med * 2
    med_art = fit_cover(medallion_rgb, med_size, med_size, focus_x=0.48, focus_y=0.48).convert("RGBA")
    cmask = circle_mask(med_size)
    canvas.paste(med_art, (cx - r_med, cy - r_med), cmask)

    # 3. Render SVG Architecture & Typography via rsvg-convert
    svg_text = build_svg_overlay(W, H)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        svg_path = tmp_path / "hero.svg"
        png_path = tmp_path / "hero_overlay.png"
        svg_path.write_text(svg_text, encoding="utf-8")
        subprocess.run(
            ["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path), "-o", str(png_path)],
            check=True,
        )
        with Image.open(png_path) as ov:
            overlay = ov.convert("RGBA")

    canvas = Image.alpha_composite(canvas, overlay)

    # 4. Composite Left & Right Live DP-5 Screenshots into the Frosted Carbon Dash Cards
    thumb_w, thumb_h = 346, 195
    rmask = rounded_mask(thumb_w, thumb_h, 10)
    with Image.open(LEFT_SHOT) as im_l:
        t_left = fit_cover(im_l.convert("RGB"), thumb_w, thumb_h).convert("RGBA")
        canvas.paste(t_left, (142, 200), rmask)
    with Image.open(RIGHT_SHOT) as im_r:
        t_right = fit_cover(im_r.convert("RGB"), thumb_w, thumb_h).convert("RGBA")
        canvas.paste(t_right, (1432, 200), rmask)

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([142, 200, 142 + thumb_w, 200 + thumb_h], radius=10, outline=(229, 9, 20, 215), width=2)
    draw.rounded_rectangle([1432, 200, 1432 + thumb_w, 200 + thumb_h], radius=10, outline=(217, 119, 6, 210), width=2)

    OUT_HERO.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(OUT_HERO, format="WEBP", quality=92, method=6)
    print(f"Rendered {OUT_HERO} ({W}x{H}, {OUT_HERO.stat().st_size // 1024} KiB)")


def render_wallpaper_grid() -> None:
    """Render sleek 5x3 Foundation OLED wallpaper overview grid showing all 15
    K.I.T.T. OLED plates (01-15) with custom numbered titles and corner badges."""
    cols, rows = 5, 3
    tw, th = 468, 263
    pad = 22
    header_h = 96
    label_h = 32
    cell_h = th + label_h
    footer_h = 46
    W = pad * (cols + 1) + cols * tw
    H = header_h + pad * (rows + 1) + rows * cell_h + footer_h

    img = Image.new("RGB", (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(resolve_font("Montserrat:style=Bold"), 32)
    f_sub = ImageFont.truetype(resolve_font("JetBrainsMono Nerd Font:style=Bold"), 14)
    f_lbl = ImageFont.truetype(resolve_font("JetBrainsMono Nerd Font:style=Regular"), 11.5)

    # Top header banner
    draw.rectangle([pad, 24, pad + 5, 76], fill=(229, 9, 20))
    draw.text((pad + 20, 22), "KNIGHT RIDER — K.I.T.T.", font=f_title, fill=(229, 229, 229))
    draw.text((pad + 22, 62), "FOUNDATION OLED EDITION  //  15 × 4K & 5K2K WALLPAPER COLLECTION (16:9 + 21:9 NATIVE)", font=f_sub, fill=(229, 9, 20))
    badge = "ZERO CROP  •  TRUE #000000 OLED  •  ACTIVE WALLPAPER READY"
    draw.text((W - pad - draw.textlength(badge, font=f_sub), 44), badge, font=f_sub, fill=(217, 119, 6))
    draw.rectangle([pad, header_h - 6, W - pad, header_h - 4], fill=(38, 16, 18))
    draw.rectangle([pad, header_h - 6, pad + 520, header_h - 4], fill=(229, 9, 20))

    for idx, (fname, label) in enumerate(PLATES_META):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (tw + pad)
        y0 = header_h + pad + r * (cell_h + pad)
        src = REPO_ROOT / "backgrounds" / fname
        with Image.open(src) as im:
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        img.paste(thumb, (x0, y0))
        draw.rectangle([x0, y0, x0 + tw - 1, y0 + th - 1], outline=(38, 16, 18), width=1)
        lw = draw.textlength(label, font=f_lbl)
        draw.text((x0 + (tw - lw) / 2, y0 + th + 9), label, font=f_lbl, fill=(168, 156, 158))

    # Bottom footer strip
    fy = H - footer_h + 12
    draw.rectangle([pad, fy - 10, W - pad, fy - 9], fill=(38, 16, 18))
    left_f = "PLATES 01–10: FOUNDATION OLED RE-GRADED ORIGINALS  •  PLATES 11–15: BESPOKE K.I.T.T. OLED SCENES"
    right_f = "ACTIVE WALLPAPER SUITE BY TECHAERIS"
    draw.text((pad, fy), left_f, font=f_lbl, fill=(122, 111, 112))
    draw.text((W - pad - draw.textlength(right_f, font=f_sub), fy - 1), right_f, font=f_sub, fill=(217, 119, 6))

    OUT_GRID.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_GRID, format="WEBP", quality=90, method=6)
    print(f"Rendered {OUT_GRID} ({W}x{H}, {OUT_GRID.stat().st_size // 1024} KiB)")


def main() -> int:
    render_hero()
    render_wallpaper_grid()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
