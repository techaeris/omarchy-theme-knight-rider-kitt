#!/usr/bin/env python3
"""Compose Foundation OLED 16:9 (3840x2160) and native 21:9 (5120x2160)
wallpapers for `Knight Rider — K.I.T.T.` (`knight-rider-kitt`).

Visual Direction (inspired by the cinematic energy & glossy reflections of the
excluded style reference, re-keyed strictly into Foundation OLED):
  - Pure #000000 OLED black shadow crush (OLED pixels off in voids & margins)
  - Off-palette hue stripping: purple/magenta/pink and cyan/blue casts are
    neutralized to deep obsidian charcoal (or re-keyed into subtle Tail Light
    #8A0308 -> Scanner Red #E50914 atmospheric rim light on synthwave plates)
  - Glossy specular contrast boost on K.I.T.T.'s black lacquer bodywork
  - Selective Scanner Red (#E50914 / #FF2A2A) bloom + restrained Dash Amber
    (#D97706) and cockpit Telemetry Green (#22C55E) preservation
  - Left-side soft #000000 OLED dashboard clearing & right-biased framing so
    K.I.T.T. stays unobstructed beside the left-mounted Quickshell dashboard
  - Zero cropping, zero blurred side bars: 16:9 (3840x2160) and native 21:9
    (5120x2160) masters seamlessly dissolve into pure #000000 OLED void.

Run:
  uv run --offline --with pillow --with numpy python3 scripts/compose-wallpapers.py --upscaled-dir /tmp/kitt-upscaled
"""

from __future__ import annotations

import argparse
import concurrent.futures
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_16X9_DIR = REPO_ROOT / "backgrounds"
OUT_21X9_DIR = REPO_ROOT / "backgrounds" / "ultrawide"


@dataclass(frozen=True)
class PlateSpec:
    slug: str
    mode: str             # "studio", "illustrated", "cyber", "storm", "cockpit", "purple_sky", "laser"
    black_crush: float    # Toe floor [0..0.28] pushed to pure #000000
    contrast: float       # Specular S-curve strength
    red_boost: float      # Selective Scanner Red saturation & glow boost
    amber_boost: float    # Dash Amber preservation
    keep_green: bool      # Preserve Telemetry Green LEDs (cockpit plates)
    purple_to_red: float  # 0.0 = desaturate purple to obsidian, >0 = remap atmospheric purple -> Tail Light red
    motion_energy: float  # Subtle horizontal scanner-red atmospheric streak energy
    right_bias: float     # Horizontal center offset (>0.5 shifts subject right for left HUD clearance)
    corner_clean: bool = False  # Soft OLED vignette on bottom-right corner if source has small corner badge


PLATES: list[PlateSpec] = [
    PlateSpec("01-kitt-studio-void",      "studio",      0.16, 1.30, 1.45, 0.70, False, 0.00, 0.22, 0.57),
    PlateSpec("02-kitt-crimson-vectors",  "illustrated", 0.08, 1.24, 1.38, 0.65, False, 0.00, 0.14, 0.56),
    PlateSpec("03-kitt-turbo-boost",      "illustrated", 0.14, 1.26, 1.35, 1.05, False, 0.00, 0.20, 0.55),
    PlateSpec("04-kitt-cyber-city",       "cyber",       0.17, 1.32, 1.50, 0.80, False, 0.05, 0.24, 0.58),
    PlateSpec("05-kitt-storm-pursuit",    "storm",       0.18, 1.36, 1.55, 0.75, False, 0.00, 0.28, 0.58),
    PlateSpec("06-kitt-cockpit-close",    "cockpit",     0.15, 1.24, 1.32, 1.15, True,  0.00, 0.10, 0.55),
    PlateSpec("07-kitt-cockpit-console",  "cockpit",     0.13, 1.22, 1.28, 1.15, True,  0.00, 0.08, 0.54, corner_clean=True),
    PlateSpec("08-kitt-midnight-scanner", "purple_sky",  0.14, 1.32, 1.50, 0.65, False, 0.52, 0.26, 0.56),
    PlateSpec("09-kitt-desert-pursuit",   "purple_sky",  0.16, 1.34, 1.48, 0.75, False, 0.44, 0.28, 0.58),
    PlateSpec("10-kitt-silhouette-laser", "laser",       0.15, 1.32, 1.52, 0.70, False, 0.30, 0.34, 0.56),
]


def rgb_to_hsv_np(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    v = maxc
    delta = maxc - minc
    s = np.where(maxc > 1e-6, delta / np.maximum(maxc, 1e-6), 0.0)
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    rm = mask & (maxc == r)
    gm = mask & (maxc == g) & ~rm
    bm = mask & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / delta[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / delta[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / delta[bm]) + 4.0
    h = (h * 60.0) % 360.0
    return h, s, v


def hsv_to_rgb_np(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    c = v * s
    hp = (h % 360.0) / 60.0
    x = c * (1.0 - np.abs((hp % 2.0) - 1.0))
    m = v - c
    zeros = np.zeros_like(c)
    r = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5], [c, x, zeros, zeros, x], default=c)
    g = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5], [x, c, c, x, zeros], default=zeros)
    b = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5], [zeros, zeros, x, c, c], default=x)
    return np.stack([r + m, g + m, b + m], axis=-1)


def hue_dist(h: np.ndarray, target: float) -> np.ndarray:
    d = np.abs(h - target)
    return np.minimum(d, 360.0 - d)


def grade_foundation_oled(img_rgb: Image.Image, spec: PlateSpec) -> Image.Image:
    """Apply cohesive Foundation OLED red-and-black cinematic grade."""
    arr = np.asarray(img_rgb, dtype=np.float32) / 255.0
    h, s, v = rgb_to_hsv_np(arr)

    # Identify color families in HSV
    red_mask = np.clip(1.0 - hue_dist(h, 0.0) / 26.0, 0.0, 1.0)
    amber_mask = np.clip(1.0 - hue_dist(h, 30.0) / 24.0, 0.0, 1.0)
    green_mask = np.clip(1.0 - hue_dist(h, 128.0) / 36.0, 0.0, 1.0) if spec.keep_green else np.zeros_like(h)
    purple_mask = np.clip(1.0 - hue_dist(h, 295.0) / 52.0, 0.0, 1.0)
    cool_mask = np.clip(1.0 - hue_dist(h, 210.0) / 62.0, 0.0, 1.0)

    # 1. Strip distracting off-palette hues (purple/pink, cyan/blue)
    keep_hue = np.maximum(red_mask, np.maximum(amber_mask * 0.92, green_mask * 0.95))

    if spec.purple_to_red > 0.0:
        # Remap magenta/purple atmospheric sky/flares into deep Tail Light / Scanner Red
        # while crushing darker purple into pure charcoal/black.
        p_strength = purple_mask * np.clip((s - 0.14) / 0.45, 0.0, 1.0)
        h = np.where(p_strength > 0.15, 357.0, h)
        new_s = s * (1.0 - p_strength) + (s * spec.purple_to_red * 1.15) * p_strength
        # Keep sky dramatic and moody rather than overly bright red
        v = v * (1.0 - 0.48 * p_strength * (1.0 - np.clip(v * 1.1, 0.0, 1.0)))
        s = new_s
        # Re-evaluate red_mask after remapping purple -> red
        red_mask = np.maximum(red_mask, p_strength * 0.85)
        keep_hue = np.maximum(keep_hue, p_strength * 0.85)

    # Desaturate remaining off-palette cool/purple tones into sleek neutral obsidian/silver
    desat_factor = np.clip(0.08 + 0.92 * keep_hue, 0.06, 1.0)
    if spec.mode in ("cyber", "storm"):
        # Crush bright overcast sky or cyan city glow into brooding obsidian steel
        v = v * (1.0 - 0.32 * cool_mask * np.clip(s * 1.8, 0.0, 1.0))
        if spec.mode == "storm":
            # Pull high-value sky down while keeping car specular highlights crisp
            sky_pull = np.clip((v - 0.52) / 0.48, 0.0, 1.0) * (1.0 - red_mask)
            v = v - 0.24 * sky_pull
    s = s * desat_factor

    # 2. Boost Scanner Red (#E50914 / #FF2A2A) and Dash Amber (#D97706) cleanly
    s = np.clip(
        s * (1.0 + (spec.red_boost - 1.0) * red_mask + (spec.amber_boost - 1.0) * amber_mask),
        0.0,
        1.0,
    )
    # Slightly tighten orange/pink reds toward pure laser crimson (hue ~358°..6°)
    r_shift = red_mask * np.clip((s - 0.25) / 0.5, 0.0, 1.0)
    # Pull yellowish-red slightly closer to crimson on non-turbo plates
    if spec.slug != "03-kitt-turbo-boost":
        h = np.where((h > 10.0) & (h < 28.0) & (r_shift > 0.2), h * 0.72, h)

    # 3. True #000000 OLED black crush + glossy reflection S-curve
    # Smooth toe floor: values below black_crush crush cleanly to 0.000 (#000000)
    v_crushed = np.clip((v - spec.black_crush) / max(1.0 - spec.black_crush, 1e-4), 0.0, 1.0)
    # Preserve bright red LEDs & cockpit readouts from losing punch
    emissive = np.clip((red_mask * s * v) * 2.2 + (amber_mask * s * v) * 1.4 + (green_mask * s * v) * 1.6, 0.0, 1.0)
    v_mid = np.power(v_crushed, 1.08)
    # High-contrast specular S-curve for glossy Trans Am reflections
    sc = 0.5 + np.tanh(spec.contrast * 1.85 * (v_mid - 0.5)) / (2.0 * np.tanh(spec.contrast * 0.925))
    v_out = np.clip(sc * (1.0 - 0.35 * emissive) + np.power(v, 0.82) * (0.35 * emissive), 0.0, 1.0)
    # Guarantee true #000000 in darkest 6% tail
    v_out = np.where(v_out < 0.028, 0.0, v_out)

    graded = hsv_to_rgb_np(h, s, v_out)

    # 4. Selective Scanner Red optical bloom & subtle horizontal motion streaks
    red_glow_src = np.clip((graded[..., 0] - np.maximum(graded[..., 1], graded[..., 2]) * 1.15 - 0.16) * 2.8, 0.0, 1.0)
    glow_img = Image.fromarray((red_glow_src * 255.0).astype(np.uint8), mode="L")
    w, h_px = img_rgb.size
    blur_r = max(12, int(round(min(w, h_px) * 0.022)))
    halo = np.asarray(glow_img.filter(ImageFilter.GaussianBlur(radius=blur_r)), dtype=np.float32) / 255.0

    # Add subtle scanner-red optical halo around blazing red scanner/taillights
    graded[..., 0] = np.clip(graded[..., 0] + halo * 0.42, 0.0, 1.0)
    graded[..., 1] = np.clip(graded[..., 1] + halo * 0.03, 0.0, 1.0)
    graded[..., 2] = np.clip(graded[..., 2] + halo * 0.04, 0.0, 1.0)

    # Subtle horizontal motion-streak bloom (echoing reference speed energy)
    if spec.motion_energy > 0.0:
        # Stretch red glow horizontally for cinematic anamorphic scanner streak
        small_w = max(64, w // 12)
        small_h = max(64, h_px // 2)
        streak = glow_img.resize((small_w, small_h), Image.Resampling.BILINEAR)
        streak = streak.filter(ImageFilter.GaussianBlur(radius=max(3, small_w // 28)))
        streak = streak.resize((w, h_px), Image.Resampling.BICUBIC)
        streak_arr = np.asarray(streak, dtype=np.float32) / 255.0
        strength = spec.motion_energy * 0.46
        graded[..., 0] = np.clip(graded[..., 0] + streak_arr * strength, 0.0, 1.0)
        graded[..., 1] = np.clip(graded[..., 1] + streak_arr * strength * 0.06, 0.0, 1.0)
        graded[..., 2] = np.clip(graded[..., 2] + streak_arr * strength * 0.08, 0.0, 1.0)

    # Subtle bottom-right corner cleanup on wp2490580 (removes tiny corner badge naturally)
    if spec.corner_clean:
        yy, xx = np.mgrid[0:h_px, 0:w].astype(np.float32)
        nx = xx / max(w - 1, 1)
        ny = yy / max(h_px - 1, 1)
        corner = np.clip((nx - 0.86) / 0.14, 0.0, 1.0) * np.clip((ny - 0.88) / 0.12, 0.0, 1.0)
        graded *= (1.0 - 0.96 * np.power(corner, 0.7))[..., None]

    out_im = Image.fromarray(np.clip(graded * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    # Crisp glossy reflection micro-contrast
    out_im = out_im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=4))
    return out_im


def compose_oled_canvas(graded: Image.Image, target_w: int, target_h: int, spec: PlateSpec) -> Image.Image:
    """Mount the graded artwork onto a pure #000000 OLED canvas with zero
    cropping, zero blurred side bars, seamless feathered edge dissolve, subtle
    Scanner Red atmospheric horizon energy, and left-side HUD clearing."""
    sw, sh = graded.size
    src_aspect = sw / sh
    dst_aspect = target_w / target_h

    # Pure #000000 OLED base canvas
    canvas = np.zeros((target_h, target_w, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    nx = xx / max(target_w - 1, 1)
    ny = yy / max(target_h - 1, 1)

    # Fit artwork cleanly inside target_w x target_h WITHOUT cropping the subject
    if src_aspect >= dst_aspect - 0.04:
        # Artwork fills width (or matches 16:9 closely)
        new_w = target_w
        new_h = min(target_h, int(round(target_w / src_aspect)))
        if new_h < target_h * 0.92:
            # Fit height cleanly if needed without over-cropping
            new_h = target_h
            new_w = int(round(target_h * src_aspect))
            resized = graded.resize((new_w, new_h), Image.Resampling.LANCZOS)
            # Center-crop gently only if wider than target
            if new_w > target_w:
                left = (new_w - target_w) // 2
                resized = resized.crop((left, 0, left + target_w, target_h))
                new_w = target_w
        else:
            resized = graded.resize((new_w, new_h), Image.Resampling.LANCZOS)
        x0 = (target_w - new_w) // 2
        y0 = (target_h - new_h) // 2
    else:
        # Artwork is narrower than target (e.g. 1:1 / 4:3 on 16:9, or 16:9 on 21:9 ultrawide)
        # Scale to full vertical height with ZERO crop, biased slightly right so
        # the left-side K.I.T.T. active wallpaper dashboard has clean #000000 space!
        new_h = target_h
        new_w = int(round(target_h * src_aspect))
        resized = graded.resize((new_w, new_h), Image.Resampling.LANCZOS)
        avail_x = target_w - new_w
        # Right bias keeps K.I.T.T. framed clear of the left-side dashboard
        bias = spec.right_bias if dst_aspect > 2.0 else min(0.64, spec.right_bias + 0.04)
        x0 = int(round(avail_x * bias))
        y0 = 0

    art_arr = np.asarray(resized, dtype=np.float32) / 255.0
    ah, aw = art_arr.shape[:2]

    # Build smooth edge-feather mask ONLY on sides that meet pure #000000 OLED canvas
    alpha = np.ones((ah, aw), dtype=np.float32)
    feather_x = max(48, int(round(aw * 0.14)))
    feather_y = max(32, int(round(ah * 0.10)))

    if x0 > 4:
        ramp = np.linspace(0.0, 1.0, feather_x, dtype=np.float32)
        ramp = ramp * ramp * (3.0 - 2.0 * ramp)  # smoothstep
        alpha[:, :feather_x] *= ramp[None, :]
    if x0 + aw < target_w - 4:
        ramp = np.linspace(1.0, 0.0, feather_x, dtype=np.float32)
        ramp = ramp * ramp * (3.0 - 2.0 * ramp)
        alpha[:, -feather_x:] *= ramp[None, :]
    if y0 > 4:
        ramp = np.linspace(0.0, 1.0, feather_y, dtype=np.float32)
        ramp = ramp * ramp * (3.0 - 2.0 * ramp)
        alpha[:feather_y, :] *= ramp[:, None]
    if y0 + ah < target_h - 4:
        ramp = np.linspace(1.0, 0.0, feather_y, dtype=np.float32)
        ramp = ramp * ramp * (3.0 - 2.0 * ramp)
        alpha[-feather_y:, :] *= ramp[:, None]

    # Add ultra-subtle Tail Light (#8A0308) atmospheric horizon band behind void wings
    if x0 > 16 or (x0 + aw < target_w - 16):
        horiz_band = np.exp(-((ny - 0.56) / 0.18) ** 2)
        cx_art = (x0 + aw * 0.5) / target_w
        dist_x = np.exp(-((nx - cx_art) / 0.42) ** 2)
        atmos = horiz_band * dist_x * 0.075
        canvas[..., 0] += atmos * (229.0 / 255.0)
        canvas[..., 1] += atmos * (9.0 / 255.0)
        canvas[..., 2] += atmos * (20.0 / 255.0)

    # Composite feathered artwork onto the #000000 OLED canvas
    roi = canvas[y0:y0 + ah, x0:x0 + aw]
    canvas[y0:y0 + ah, x0:x0 + aw] = roi * (1.0 - alpha[..., None]) + art_arr * alpha[..., None]

    # Left-side soft OLED clearing vignette so left-mounted Quickshell K.I.T.T.
    # dashboard text/LEDs stay razor-sharp without ever muddying K.I.T.T. on the right
    left_zone = 0.23 if dst_aspect > 2.0 else 0.27
    left_fade = np.clip((nx - 0.02) / left_zone, 0.0, 1.0)
    left_fade = left_fade * left_fade * (3.0 - 2.0 * left_fade)
    # Keep at least 26% of artwork visible behind the left side (never hard blackout)
    canvas *= (0.26 + 0.74 * left_fade)[..., None]

    # Subtle top-bar OLED strip darken (top 3.5% fades gracefully into invisible #000000 bar)
    top_fade = np.clip(ny / 0.045, 0.0, 1.0)
    top_fade = top_fade * top_fade * (3.0 - 2.0 * top_fade)
    canvas *= (0.35 + 0.65 * top_fade)[..., None]

    # Enforce true #000000 OLED zero-floor on near-black pixels
    luma = 0.2126 * canvas[..., 0] + 0.7152 * canvas[..., 1] + 0.0722 * canvas[..., 2]
    canvas = np.where((luma < 0.014)[..., None], 0.0, canvas)

    return Image.fromarray(np.clip(canvas * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def process_one(spec: PlateSpec, upscaled_dir: Path) -> str:
    src_path = upscaled_dir / f"{spec.slug}.png"
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing upscaled source: {src_path}")

    with Image.open(src_path) as im:
        rgb = im.convert("RGB")

    # Downscale giant 8K+ intermediates to ~4096 long edge before pixel grading for speed & crispness
    max_dim = max(rgb.size)
    if max_dim > 4400:
        scale = 4400.0 / max_dim
        rgb = rgb.resize((int(round(rgb.width * scale)), int(round(rgb.height * scale))), Image.Resampling.LANCZOS)

    graded = grade_foundation_oled(rgb, spec)

    out_16x9 = OUT_16X9_DIR / f"{spec.slug}.jpg"
    out_21x9 = OUT_21X9_DIR / f"{spec.slug}.jpg"

    img_16x9 = compose_oled_canvas(graded, 3840, 2160, spec)
    img_16x9.save(out_16x9, format="JPEG", quality=94, subsampling=0, optimize=True)

    img_21x9 = compose_oled_canvas(graded, 5120, 2160, spec)
    img_21x9.save(out_21x9, format="JPEG", quality=94, subsampling=0, optimize=True)

    return f"{spec.slug}: 16:9 ({out_16x9.stat().st_size // 1024} KiB) + 21:9 ({out_21x9.stat().st_size // 1024} KiB)"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upscaled-dir", type=Path, default=Path("/tmp/kitt-upscaled"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    OUT_16X9_DIR.mkdir(parents=True, exist_ok=True)
    OUT_21X9_DIR.mkdir(parents=True, exist_ok=True)

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(process_one, spec, args.upscaled_dir) for spec in PLATES]
        for fut in concurrent.futures.as_completed(futs):
            print("  [OK]", fut.result())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
