#!/usr/bin/env python3
"""Apply cohesive Foundation OLED editorial typography lockups & subtle
`K.I.T.T. OLED • techaeris` mark to all 15 Knight Rider — K.I.T.T. wallpapers
(both 16:9 3840x2160 and native 21:9 5120x2160 masters).

Also grades and composes the 5 newly generated AI-upscaled plates (11–15)
before branding all 15 plates cleanly from unbranded intermediates.

Run:
  uv run --offline --with pillow --with numpy python3 scripts/brand-wallpapers.py
"""

from __future__ import annotations

import argparse
import concurrent.futures
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import numpy as np
from PIL import Image, ImageFilter

REPO_ROOT = Path(__file__).resolve().parent.parent
BG_16X9_DIR = REPO_ROOT / "backgrounds"
BG_21X9_DIR = REPO_ROOT / "backgrounds" / "ultrawide"


@dataclass(frozen=True)
class BrandSpec:
    slug: str
    number: str
    title: str
    corner: str       # "bottom-right" or "top-right" (never collides with left HUD)
    is_new_gen: bool = False
    black_crush: float = 0.05
    contrast: float = 1.12
    red_boost: float = 1.16


BRAND_SPECS: list[BrandSpec] = [
    BrandSpec("01-kitt-studio-void",       "01", "Studio Void — Emergence",          "top-right"),
    BrandSpec("02-kitt-crimson-vectors",   "02", "Crimson Vectors — Velocity Grid",  "bottom-right"),
    BrandSpec("03-kitt-turbo-boost",       "03", "Turbo Boost — Overdrive",          "bottom-right"),
    BrandSpec("04-kitt-cyber-city",        "04", "Midnight Skyline — Pursuit",       "bottom-right"),
    BrandSpec("05-kitt-storm-pursuit",     "05", "Obsidian Storm — Interceptor",     "bottom-right"),
    BrandSpec("06-kitt-cockpit-close",     "06", "Cockpit Telemetry — Voice Box",    "bottom-right"),
    BrandSpec("07-kitt-cockpit-console",   "07", "Command Console — Switch Pods",    "top-right"),
    BrandSpec("08-kitt-midnight-scanner",  "08", "Midnight Scanner — Silhouette",    "bottom-right"),
    BrandSpec("09-kitt-desert-pursuit",    "09", "Desert Pursuit — Red Horizon",     "top-right"),
    BrandSpec("10-kitt-silhouette-laser",  "10", "Laser Silhouette — Night Mist",    "top-right"),
    BrandSpec("11-kitt-midnight-highway",  "11", "Highway Run — Afterburner",        "top-right",    is_new_gen=True, black_crush=0.05, contrast=1.14, red_boost=1.18),
    BrandSpec("12-kitt-obsidian-mist",     "12", "Obsidian Mist — Low Profile",      "top-right",    is_new_gen=True, black_crush=0.06, contrast=1.14, red_boost=1.18),
    BrandSpec("13-kitt-scanner-macro",     "13", "Anamorphic Array — Scanner Macro", "bottom-right", is_new_gen=True, black_crush=0.05, contrast=1.12, red_boost=1.15),
    BrandSpec("14-kitt-crimson-canyon",    "14", "Crimson Canyon — Dusk Watch",      "top-right",    is_new_gen=True, black_crush=0.05, contrast=1.15, red_boost=1.18),
    BrandSpec("15-kitt-rain-asphalt",      "15", "Rain Slick — Underchassis Glow",   "top-right",    is_new_gen=True, black_crush=0.06, contrast=1.16, red_boost=1.20),
]


def resolve_font_family(candidates: list[str], fallback: str) -> str:
    if not shutil.which("fc-match"):
        return fallback
    for cand in candidates:
        try:
            fam = subprocess.check_output(
                ["fc-match", "-f", "%{family}", cand],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            base = cand.split(":")[0].lower()
            if fam and base in fam.lower():
                return fam.split(",")[0].strip()
        except Exception:
            continue
    return fallback


def grade_new_oled(img_rgb: Image.Image, spec: BrandSpec) -> Image.Image:
    """Gentle Foundation OLED finishing grade for the 5 newly generated plates:
    true #000000 OLED toe crush, glossy reflection contrast, crisp Scanner Red."""
    arr = np.asarray(img_rgb, dtype=np.float32) / 255.0

    # Strip any accidental blue/purple cast while preserving red/amber highlights
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    delta = maxc - minc
    s = np.where(maxc > 1e-6, delta / np.maximum(maxc, 1e-6), 0.0)

    # Pure red dominance mask
    red_dom = np.clip((r - np.maximum(g, b) * 1.15) * 2.8, 0.0, 1.0)
    # Warm amber dominance mask
    amber_dom = np.clip((r - b * 1.25) * 1.8 * np.clip(g / np.maximum(r, 1e-5), 0.2, 0.8), 0.0, 1.0)
    keep = np.maximum(red_dom, amber_dom)

    # Desaturate stray cool tints cleanly
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    desat_amt = np.clip(1.0 - keep * 1.4, 0.0, 0.75) * np.clip((b - r) * 3.0, 0.0, 1.0)
    r = r * (1.0 - desat_amt) + luma * desat_amt
    g = g * (1.0 - desat_amt) + luma * desat_amt
    b = b * (1.0 - desat_amt) + luma * desat_amt

    # Subtle Scanner Red boost
    r = np.clip(r + red_dom * (spec.red_boost - 1.0) * 0.25, 0.0, 1.0)
    graded = np.stack([r, g, b], axis=-1)

    # Smooth OLED #000000 toe crush + crisp glossy contrast
    luma2 = 0.2126 * graded[..., 0] + 0.7152 * graded[..., 1] + 0.0722 * graded[..., 2]
    v_crushed = np.clip((luma2 - spec.black_crush) / max(1.0 - spec.black_crush, 1e-4), 0.0, 1.0)
    sc = 0.5 + np.tanh(spec.contrast * 1.65 * (v_crushed - 0.5)) / (2.0 * np.tanh(spec.contrast * 0.825))
    gain = np.where(luma2 > 1e-4, sc / np.maximum(luma2, 1e-4), 0.0)
    graded = np.clip(graded * gain[..., None], 0.0, 1.0)

    # Guarantee pure #000000 OLED floor on deepest shadows
    luma3 = 0.2126 * graded[..., 0] + 0.7152 * graded[..., 1] + 0.0722 * graded[..., 2]
    graded = np.where((luma3 < 0.015)[..., None], 0.0, graded)

    out = Image.fromarray(np.clip(graded * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    return out.filter(ImageFilter.UnsharpMask(radius=1.4, percent=48, threshold=3))


def mount_on_oled(graded: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Mount onto 16:9 (3840x2160) or 21:9 (5120x2160) pure #000000 OLED canvas
    with zero cropping, zero blurred side bars, and quiet dark left-third HUD clearance."""
    sw, sh = graded.size
    src_aspect = sw / sh
    dst_aspect = target_w / target_h

    canvas = np.zeros((target_h, target_w, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    nx = xx / max(target_w - 1, 1)
    ny = yy / max(target_h - 1, 1)

    if abs(src_aspect - dst_aspect) <= 0.06:
        resized = graded.resize((target_w, target_h), Image.Resampling.LANCZOS)
        art_arr = np.asarray(resized, dtype=np.float32) / 255.0
        canvas = art_arr
    else:
        # 16:9 artwork on 21:9 ultrawide: full vertical bleed biased right for left HUD
        new_h = target_h
        new_w = int(round(target_h * src_aspect))
        resized = graded.resize((new_w, new_h), Image.Resampling.LANCZOS)
        art_arr = np.asarray(resized, dtype=np.float32) / 255.0
        ah, aw = art_arr.shape[:2]
        x0 = int(round((target_w - aw) * 0.72))
        alpha = np.ones((ah, aw), dtype=np.float32)
        fx = max(64, int(round(aw * 0.14)))
        if x0 > 4:
            ramp = np.linspace(0.0, 1.0, fx, dtype=np.float32)
            ramp = ramp * ramp * (3.0 - 2.0 * ramp)
            alpha[:, :fx] *= ramp[None, :]
        if x0 + aw < target_w - 4:
            ramp = np.linspace(1.0, 0.0, fx, dtype=np.float32)
            ramp = ramp * ramp * (3.0 - 2.0 * ramp)
            alpha[:, -fx:] *= ramp[None, :]
        canvas[:, x0:x0 + aw] = art_arr * alpha[..., None]

    # Gentle left-third OLED fade so active wallpaper dashboard text stays razor sharp
    left_zone = 0.22 if dst_aspect > 2.0 else 0.26
    left_fade = np.clip((nx - 0.02) / left_zone, 0.0, 1.0)
    left_fade = left_fade * left_fade * (3.0 - 2.0 * left_fade)
    canvas *= (0.34 + 0.66 * left_fade)[..., None]

    # Top bar dark OLED fade
    top_fade = np.clip(ny / 0.042, 0.0, 1.0)
    top_fade = top_fade * top_fade * (3.0 - 2.0 * top_fade)
    canvas *= (0.40 + 0.60 * top_fade)[..., None]

    luma = 0.2126 * canvas[..., 0] + 0.7152 * canvas[..., 1] + 0.0722 * canvas[..., 2]
    canvas = np.where((luma < 0.012)[..., None], 0.0, canvas)
    return Image.fromarray(np.clip(canvas * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def build_lockup_svg(w: int, h: int, spec: BrandSpec, sans_font: str, mono_font: str) -> str:
    """Build crisp Foundation OLED right-corner editorial typography lockup:
      - Vertical Scanner Red (#E50914) -> Laser Crimson (#FF2A2A) accent bar
      - Main Title:  KNIGHT RIDER — K.I.T.T. (#E5E5E5, geometric sans)
      - Subtitle:    FOUNDATION OLED EDITION (#E50914, tracked mono)
      - Plate Name:  01 // Studio Void — Emergence (#D97706 num + #8E8384 title)
      - Subtle Mark: K.I.T.T. OLED • techaeris (~25% opacity in opposite right corner)
    """
    s = h / 2160.0  # 1.0 at 2160p (both 3840x2160 and 5120x2160)
    margin_r = round(112.0 * s, 1)
    margin_top = round(144.0 * s, 1)    # Safely below Omarchy top bar
    margin_bot = round(106.0 * s, 1)

    bar_w = round(5.5 * s, 1)
    bar_h = round(166.0 * s, 1)
    bar_x = round(w - margin_r - bar_w, 1)
    text_rx = round(bar_x - 28.0 * s, 1)

    if spec.corner == "top-right":
        bar_y = margin_top
        mark_y = round(h - 54.0 * s, 1)
        scrim_cy = bar_y + bar_h * 0.5
    else:
        bar_y = round(h - margin_bot - bar_h, 1)
        mark_y = round(margin_top + 14.0 * s, 1)
        scrim_cy = bar_y + bar_h * 0.5

    title_px = round(56.0 * s, 1)
    sub_px = round(20.0 * s, 1)
    plate_px = round(22.0 * s, 1)
    mark_px = round(16.5 * s, 1)

    title_y = round(bar_y + 52.0 * s, 1)
    sub_y = round(bar_y + 92.0 * s, 1)
    rule_y = round(bar_y + 114.0 * s, 1)
    plate_y = round(bar_y + 150.0 * s, 1)
    rule_w = round(560.0 * s, 1)
    rule_x = round(text_rx - rule_w, 1)

    sans_esc = xml_escape(sans_font)
    mono_esc = xml_escape(mono_font)
    plate_title_esc = xml_escape(spec.title.upper())

    scrim_rx = round(680.0 * s, 1)
    scrim_ry = round(230.0 * s, 1)
    scrim_cx = round(w - margin_r - 240.0 * s, 1)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="redBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FF2A2A"/>
      <stop offset="55%" stop-color="#E50914"/>
      <stop offset="100%" stop-color="#8A0308"/>
    </linearGradient>
    <linearGradient id="ruleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#261012" stop-opacity="0.0"/>
      <stop offset="35%" stop-color="#261012" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#E50914" stop-opacity="0.85"/>
    </linearGradient>
    <radialGradient id="lockupScrim" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.72"/>
      <stop offset="58%" stop-color="#000000" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.0"/>
    </radialGradient>
    <filter id="barGlow" x="-160%" y="-15%" width="420%" height="130%">
      <feGaussianBlur stdDeviation="{round(8.0 * s, 1)}"/>
    </filter>
  </defs>

  <!-- Soft #000000 OLED legibility scrim behind editorial lockup -->
  <ellipse cx="{scrim_cx}" cy="{scrim_cy:.1f}" rx="{scrim_rx}" ry="{scrim_ry}" fill="url(#lockupScrim)"/>

  <!-- Glowing vertical Scanner Red -> Laser Crimson accent bar -->
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="2" fill="#FF2A2A" opacity="0.42" filter="url(#barGlow)"/>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="2" fill="url(#redBar)"/>

  <!-- Main Title -->
  <text x="{text_rx}" y="{title_y}" text-anchor="end" font-family="{sans_esc}" font-size="{title_px}" font-weight="700" letter-spacing="{round(4.0 * s, 1)}" fill="#E5E5E5">KNIGHT RIDER — K.I.T.T.</text>

  <!-- Subtitle -->
  <text x="{text_rx}" y="{sub_y}" text-anchor="end" font-family="{mono_esc}" font-size="{sub_px}" font-weight="700" letter-spacing="{round(4.6 * s, 1)}" fill="#E50914">FOUNDATION OLED EDITION</text>

  <!-- Razor Smoked Ruby -> Scanner Red divider -->
  <rect x="{rule_x}" y="{rule_y}" width="{rule_w}" height="{round(1.8 * s, 1)}" fill="url(#ruleGrad)"/>

  <!-- Custom Numbered Plate Title -->
  <text x="{text_rx}" y="{plate_y}" text-anchor="end" font-family="{mono_esc}" font-size="{plate_px}" font-weight="600" letter-spacing="{round(2.2 * s, 1)}">
    <tspan fill="#D97706" font-weight="700">{spec.number} //</tspan><tspan dx="{round(12.0 * s, 1)}" fill="#A89C9E">{plate_title_esc}</tspan>
  </text>

  <!-- Subtle understated signature mark (~25% opacity) -->
  <text x="{round(w - margin_r, 1)}" y="{mark_y}" text-anchor="end" font-family="{mono_esc}" font-size="{mark_px}" font-weight="600" letter-spacing="{round(2.4 * s, 1)}" fill="#E5E5E5" fill-opacity="0.25">K.I.T.T. OLED  •  techaeris</text>
</svg>
"""


def stamp_branding(img: Image.Image, spec: BrandSpec, sans_font: str, mono_font: str) -> Image.Image:
    w, h = img.size
    svg = build_lockup_svg(w, h, spec, sans_font, mono_font)
    with tempfile.TemporaryDirectory() as tmp:
        sp = Path(tmp) / "lockup.svg"
        pp = Path(tmp) / "lockup.png"
        sp.write_text(svg, encoding="utf-8")
        subprocess.run(
            ["rsvg-convert", "-w", str(w), "-h", str(h), str(sp), "-o", str(pp)],
            check=True,
        )
        with Image.open(pp) as ov:
            base = img.convert("RGBA")
            base.alpha_composite(ov.convert("RGBA"))
            return base.convert("RGB")


def process_spec(
    spec: BrandSpec,
    clean_16_dir: Path,
    clean_21_dir: Path,
    upscaled_new_dir: Path,
    sans_font: str,
    mono_font: str,
) -> str:
    if spec.is_new_gen:
        up_path = upscaled_new_dir / f"{spec.slug}.png"
        if not up_path.is_file():
            raise FileNotFoundError(f"Missing upscaled new plate: {up_path}")
        with Image.open(up_path) as im:
            rgb = im.convert("RGB")
        if max(rgb.size) > 4400:
            sc = 4400.0 / max(rgb.size)
            rgb = rgb.resize((int(round(rgb.width * sc)), int(round(rgb.height * sc))), Image.Resampling.LANCZOS)
        graded = grade_new_oled(rgb, spec)
        img16 = mount_on_oled(graded, 3840, 2160)
        img21 = mount_on_oled(graded, 5120, 2160)
    else:
        p16 = clean_16_dir / f"{spec.slug}.jpg"
        p21 = clean_21_dir / f"{spec.slug}.jpg"
        with Image.open(p16) as im16:
            img16 = im16.convert("RGB")
        with Image.open(p21) as im21:
            img21 = im21.convert("RGB")

    branded16 = stamp_branding(img16, spec, sans_font, mono_font)
    branded21 = stamp_branding(img21, spec, sans_font, mono_font)

    out16 = BG_16X9_DIR / f"{spec.slug}.jpg"
    out21 = BG_21X9_DIR / f"{spec.slug}.jpg"
    branded16.save(out16, format="JPEG", quality=94, subsampling=0, optimize=True)
    branded21.save(out21, format="JPEG", quality=94, subsampling=0, optimize=True)
    return f"{spec.number} {spec.slug} [{spec.corner}]: 16:9 ({out16.stat().st_size // 1024} KiB) + 21:9 ({out21.stat().st_size // 1024} KiB)"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clean-16-dir", type=Path, required=True)
    parser.add_argument("--clean-21-dir", type=Path, required=True)
    parser.add_argument("--upscaled-new-dir", type=Path, default=Path("/tmp/kitt-upscaled-new5"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    sans_font = resolve_font_family(["Montserrat", "Commissioner", "Adwaita Sans", "Noto Sans"], "sans-serif")
    mono_font = resolve_font_family(["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono"], "monospace")
    print(f"Typography fonts: sans={sans_font!r}, mono={mono_font!r}")

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            pool.submit(process_spec, spec, args.clean_16_dir, args.clean_21_dir, args.upscaled_new_dir, sans_font, mono_font)
            for spec in BRAND_SPECS
        ]
        for fut in concurrent.futures.as_completed(futs):
            print("  [OK]", fut.result())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
