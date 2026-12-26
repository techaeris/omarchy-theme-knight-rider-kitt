<div align="center">

<img src="assets/hero.webp" alt="Knight Rider — K.I.T.T. Hero Banner" width="100%" />

# Knight Rider — K.I.T.T.

**A full-suite Foundation OLED Omarchy desktop theme & clickable Quickshell active wallpaper dashboard for Arch Linux & Hyprland — built on true `#000000` OLED Void, Carbon Dash chrome, blazing Scanner Red & Laser Crimson accents, restrained Dash Amber telemetry, and 15 native 16:9 + 21:9 K.I.T.T. OLED plates.**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-E50914?style=for-the-badge&labelColor=000000)](https://omarchy.org/)
[![Palette: Foundation OLED](https://img.shields.io/badge/Palette-Foundation%20OLED-FF2A2A?style=for-the-badge&labelColor=000000)](#color-palette--contrast-matrix)
[![Active Wallpaper: Quickshell](https://img.shields.io/badge/Active%20Wallpaper-Quickshell%20HUD-D97706?style=for-the-badge&labelColor=000000)](#active-wallpaper-dashboard-quickshell)
[![Wallpapers: 15 × OLED Plates](https://img.shields.io/badge/Wallpapers-15%20%C3%97%20OLED%20Plates-E5E5E5?style=for-the-badge&labelColor=000000)](#complete-15-plate-foundation-oled-wallpaper-collection)
[![Lockscreens: 3 QML + Hyprlock](https://img.shields.io/badge/Lockscreens-3%20QML%20%2B%20Hyprlock-22C55E?style=for-the-badge&labelColor=000000)](#lockscreen-suite-hyprlock--3-qml-presets)
[![Cursors: KittScanner](https://img.shields.io/badge/Cursors-KittScanner-8A0308?style=for-the-badge&labelColor=000000)](#custom-cursor-pack--kittscanner)
[![License: MIT](https://img.shields.io/badge/License-MIT-261012?style=for-the-badge&labelColor=000000)](LICENSE)

<br />

### Quick Install

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-knight-rider-kitt
```

</div>

---

## Design Philosophy & Typography

**Knight Rider — K.I.T.T.** (`knight-rider-kitt`) translates the iconic 1982 Pontiac Trans Am cockpit of the *Knight Industries Two Thousand* into a disciplined, glare-free **Foundation OLED** desktop environment:

- **True Void (`#000000`) & Carbon Dash (`#0A0607`):** Pure OLED black backgrounds (turning OLED pixels completely off across terminals, editors, margins, and wallpaper voids) paired with subtle dark-ruby Carbon Dash cards and razor-thin **Smoked Ruby** (`#261012`) hairline borders.
- **Scanner Red (`#E50914`) & Laser Crimson (`#FF2A2A`):** Primary focus chrome, active Hyprland `45deg` window borders (`#E50914` → `#FF2A2A` → `#8A0308`), the animated Larson scanner bar, and glowing 3-column Voice Synthesis LEDs.
- **Restrained Telemetry Accents (`#D97706` / `#22C55E`):** **Dash Amber** warnings/memory gauges and **Telemetry Green** nominal/battery indicators for instant cockpit scanability without rainbow clutter.
- **Console Silver (`#E5E5E5`) Typography:** Achieves **16.67:1 (WCAG AAA)** contrast against `#000000` True Void, pairing crisp geometric sans (**`Montserrat`** / **`Commissioner`**) headings with **`JetBrainsMono Nerd Font`** telemetry readouts.

---

## Active Wallpaper Dashboard (Quickshell)

Unlike static wallpaper themes, **Knight Rider — K.I.T.T.** ships a native Omarchy 4.6+ Quickshell service plugin (**`techaeris.kitt-dash`** in [`plugin/`](plugin/)) that turns your desktop into a live, clickable cockpit console:

- **Layer-Shell Mounting (`WlrLayer.Bottom`):** Mounted along the left edge of every connected monitor via `Quickshell.Wayland` with `WlrKeyboardFocus.None` and `ExclusionMode.Ignore`. Tiled and floating windows glide seamlessly above it, while clicking directly on the bare desktop interacts with controls without stealing window focus.
- **`VOICE SYNTHESIS` LED Visualizer:** Classic 3-column glowing red K.I.T.T. voice modulator (3–5 lit red bars at idle, animating energetically to 5–7 bars whenever local audio playback or AI agent activity is detected) paired with a live mini Larson scanner in the header strip.
- **`DRIVE MODE` Power-Profile Pills (`AUTO` / `NORMAL` / `PURSUIT` / `SUPER PURSUIT`):** Clickable cockpit buttons wired directly to `powerprofilesctl` (`power-saver`, `balanced`, and `performance`).
- **Live Hardware Telemetry (`XPS 16 SYSTEMS TELEMETRY`):** Polled every 2 seconds by the zero-dependency Python stdlib [`plugin/collector.py`](plugin/collector.py) directly from `/proc` and `/sys` — displaying CPU utilization + thread count, RAM usage, battery percentage/status/wattage, `coretemp` CPU thermal, and deduplicated `dell_smm` dual-fan RPMs with zero network calls.
- **Click-to-Focus `ACTIVE SESSIONS`:** Lists live Antigravity (`agy`) and CLI AI agent sessions labeled by real conversation/window title, workspace badge, CPU%, and memory footprint — clicking any row dispatches a hardened `hyprctl` window-focus jump directly to that session's workspace and window.
- **Automatic Theme Lifecycle:** Starts automatically when `knight-rider-kitt` activates and cleanly hides/stops its telemetry collector when switching to any other Omarchy theme via [`hooks/theme-set`](hooks/theme-set) and a reactive `FileView` watching `~/.local/state/omarchy/current/theme.name`.

### Active Wallpaper IPC Controls

```bash
omarchy-shell kitt-dash status          # JSON status (shown, mode, snapshot age)
omarchy-shell kitt-dash raise           # raise above windows / lower back to desktop
omarchy-shell kitt-dash toggle          # hide / show while on knight-rider-kitt
omarchy-shell kitt-dash setMode PURSUIT # AUTO | NORMAL | PURSUIT | SUPER PURSUIT
```

---

## Live Screenshot Gallery

### Regular Display Hero (`DP-5` `2560×1440` • 16:9) & Active Wallpaper Close-Up

<div align="center">
  <img src="screenshots/01-desktop-dp5.webp" alt="Knight Rider K.I.T.T. Live Desktop on 16:9 DP-5" width="100%" />
  <br />
  <em>Live 16:9 desktop showing the Omarchy top bar, <code>10 // Laser Silhouette — Night Mist</code> Foundation OLED plate, and the clickable left-mounted <code>techaeris.kitt-dash</code> Quickshell active wallpaper dashboard</em>
</div>

<br />

<div align="center">
  <img src="screenshots/01b-active-wallpaper-closeup-dp5.webp" alt="K.I.T.T. Active Wallpaper Dashboard Close-Up" width="64%" />
  <br />
  <em>Active wallpaper dashboard detail — live 3-column <code>VOICE SYNTHESIS</code> red LEDs, active <code>PURSUIT</code> mode pill, segmented <code>XPS 16 SYSTEMS TELEMETRY</code> gauges, and clickable <code>ACTIVE SESSIONS</code></em>
</div>

### Widescreen Ultrawide Showcases (`DP-7` `5120×2160` • 21:9 Native)

<div align="center">
  <img src="screenshots/widescreen-desktop.png" alt="Knight Rider K.I.T.T. Native 21:9 Ultrawide Desktop on DP-7" width="100%" />
  <br />
  <em>Native <code>5120×2160</code> (21:9) ultrawide framing on <code>DP-7</code> (<code>10 // Laser Silhouette — Night Mist</code>) — zero cropping, zero blurred side bars, with the left-mounted active wallpaper console breathing in pure <code>#000000</code> OLED void</em>
</div>

<br />

<div align="center">
  <img src="screenshots/widescreen-active-wallpaper.png" alt="Knight Rider K.I.T.T. Widescreen Active Wallpaper on Obsidian Mist" width="100%" />
  <br />
  <em>Second <code>21:9</code> ultrawide showcase (<code>12 // Obsidian Mist — Low Profile</code>) demonstrating right-biased OLED framing keeping K.I.T.T. unobstructed beside the live operations dashboard</em>
</div>

### Terminal Suite — Ghostty, Custom Scanner `fastfetch`, Starship & `btop`

<div align="center">
  <img src="screenshots/02-terminal-suite-dp5.webp" alt="Ghostty Terminal Suite with K.I.T.T. Scanner Fastfetch, Starship Prompt, and btop" width="100%" />
  <br />
  <em>Side-by-side Ghostty showcase featuring the custom red Larson scanner + voice-box <code>fastfetch</code> emblem, Foundation OLED <code>starship.toml</code> prompt, and custom <code>btop</code> telemetry theme</em>
</div>

### App Launcher & Themed Notifications

<div align="center">
  <img src="screenshots/07-launcher-notifications-dp5.webp" alt="Knight Rider K.I.T.T. App Launcher and Notifications" width="100%" />
  <br />
  <em>Foundation OLED Omarchy Shell app launcher with Scanner Red focus chrome and auto-themed crimson icons alongside live themed notification toasts</em>
</div>

### Lockscreen Suite (`hyprlock` + 3 Lockscreen Explorer QML Presets)

| **1. `KittScannerCard.qml`** (`my-kittscannercard` — Default) | **2. `KittVoidDash.qml`** (`my-kittvoiddash` — Void Dash) |
| :---: | :---: |
| ![KittScannerCard Lockscreen](screenshots/04-lockscreen-card-dp5.webp) | ![KittVoidDash Lockscreen](screenshots/05-lockscreen-dash-dp5.webp) |

<div align="center">
  <img src="screenshots/06-lockscreen-split-dp5.webp" alt="KittSplitConsole Two-Column Lockscreen" width="82%" />
  <br />
  <em><strong>3. <code>KittSplitConsole.qml</code></strong> (<code>my-kittsplitconsole</code>) — two-column cockpit console split layout with vertical Scanner Red divider and real Lockscreen Explorer avatar binding</em>
</div>

### Custom Screensavers (Larson Scanner & Voice Synthesis Box)

| **Default Scanner (`kitt-scanner.txt`)** | **Alternate Voice Box (`kitt-voicebox.txt`)** |
| :---: | :---: |
| ![K.I.T.T. Scanner Screensaver](screenshots/03-screensaver-dp5.webp) | ![K.I.T.T. Voice Box Screensaver](screenshots/03b-screensaver-voicebox-dp5.webp) |

### Custom Cursor Pack — `KittScanner`

<div align="center">
  <img src="screenshots/08-cursors-kittscanner.webp" alt="KittScanner Dual Cursor Pack Showcase" width="100%" />
  <br />
  <em>Dual multi-size XCursor (<code>24/32/48 px</code> — 24 shapes, 70 symlinks) + native SVG Hyprcursor (<code>24 .hlc</code> archives) featuring a matte-black Trans Am wedge pointer with Laser Crimson highlight and an 8-frame sweeping red Larson scanner wait spinner</em>
</div>

---

## Color Palette — Contrast Matrix

All primary foreground and telemetry tokens in [`colors.toml`](colors.toml) are contrast-verified against **True Void** (`#000000`):

| Role | Token / Name | Hex | Contrast vs `#000000` | Usage |
| :--- | :--- | :---: | :---: | :--- |
| Primary Background (`color0`) | **True Void** | `#000000` | — | Pure OLED black terminals, editors, margins, voids |
| Elevated Surface | **Carbon Dash** | `#0A0607` | — | Active wallpaper console, popups, lockscreen cards |
| Selection / Hairline Chrome (`color8`) | **Smoked Ruby** | `#261012` | — | Razor-thin card borders, dividers, inactive chrome |
| Primary Accent (`color1`) | **Scanner Red** | `#E50914` | `4.38:1` (**AA-Large / UI**) | Active borders, focus rings, mode pills, voice box |
| Bright Red (`color9`) | **Laser Crimson** | `#FF2A2A` | `5.62:1` (**AA**) | Active scanner head, cursor, error highlights |
| Deep Red (`brown`) | **Tail Light** | `#8A0308` | `2.10:1` *(decorative)* | Scanner trail gradient tail & dark border end-stop |
| Secondary Accent (`color3` / `color11`) | **Dash Amber** | `#D97706` (`#F59E0B` bright) | `6.59:1` (**AA+**) / `9.78:1` (**AAA**) | Memory gauges, plate indices, warnings, thermal watch |
| Success / Green (`color2` / `color10`) | **Telemetry Green** | `#22C55E` (`#4ADE80` bright) | `9.22:1` (**AAA**) / `12.05:1` (**AAA**) | Nominal status dot, battery gauge, live session badge |
| Magenta (`color5`) | **Crimson Magenta** | `#C81E4B` | `3.74:1` (**AA-Large / UI**) | Secondary syntax & telemetry accent |
| Primary / Bright Foreground (`color7` / `color15`) | **Console Silver** | `#E5E5E5` | `16.67:1` (**AAA**) | Body text, headings, lockscreen clocks, readouts |
| Muted Foreground (`muted`) | **Gunmetal Ash** | `#7A6F70` | `4.34:1` (**AA-Large / UI**) | Section labels, timestamps, secondary metadata |
| Hyprland Active Border | **Scanner → Crimson → Tail (`45deg`)** | `#E50914` → `#FF2A2A` → `#8A0308` | — | Active window gradient border |

---

## Complete 15-Plate Foundation OLED Wallpaper Collection

<div align="center">
  <img src="screenshots/09-wallpapers-15x4k.webp" alt="All 15 Knight Rider K.I.T.T. Foundation OLED Wallpapers" width="100%" />
</div>

All **15 K.I.T.T. Foundation OLED plates** (`01`–`10` re-graded originals + `11`–`15` bespoke OLED scenes, AI-upscaled via `high-fidelity-4x`) ship in **both** native **`3840×2160` (16:9 4K)** in [`backgrounds/`](backgrounds/) and native **`5120×2160` (21:9 5K2K)** in [`backgrounds/ultrawide/`](backgrounds/ultrawide/) — **zero cropping, zero blurred side bars**, pure `#000000` OLED void margins, left-side dashboard clearing, and cohesive right-corner editorial lockups:

| # | Filename | Custom Numbered Plate Title | Series | Lockup Placement |
| :---: | :--- | :--- | :---: | :---: |
| `01` | [`01-kitt-studio-void.jpg`](backgrounds/01-kitt-studio-void.jpg) | **01 // Studio Void — Emergence** | Core OLED | `top-right` |
| `02` | [`02-kitt-crimson-vectors.jpg`](backgrounds/02-kitt-crimson-vectors.jpg) | **02 // Crimson Vectors — Velocity Grid** | Core OLED | `bottom-right` |
| `03` | [`03-kitt-turbo-boost.jpg`](backgrounds/03-kitt-turbo-boost.jpg) | **03 // Turbo Boost — Overdrive** | Core OLED | `bottom-right` |
| `04` | [`04-kitt-cyber-city.jpg`](backgrounds/04-kitt-cyber-city.jpg) | **04 // Midnight Skyline — Pursuit** | Core OLED | `bottom-right` |
| `05` | [`05-kitt-storm-pursuit.jpg`](backgrounds/05-kitt-storm-pursuit.jpg) | **05 // Obsidian Storm — Interceptor** | Core OLED | `bottom-right` |
| `06` | [`06-kitt-cockpit-close.jpg`](backgrounds/06-kitt-cockpit-close.jpg) | **06 // Cockpit Telemetry — Voice Box** | Core OLED | `bottom-right` |
| `07` | [`07-kitt-cockpit-console.jpg`](backgrounds/07-kitt-cockpit-console.jpg) | **07 // Command Console — Switch Pods** | Core OLED | `top-right` |
| `08` | [`08-kitt-midnight-scanner.jpg`](backgrounds/08-kitt-midnight-scanner.jpg) | **08 // Midnight Scanner — Silhouette** | Core OLED | `bottom-right` |
| `09` | [`09-kitt-desert-pursuit.jpg`](backgrounds/09-kitt-desert-pursuit.jpg) | **09 // Desert Pursuit — Red Horizon** | Core OLED | `top-right` |
| `10` | [`10-kitt-silhouette-laser.jpg`](backgrounds/10-kitt-silhouette-laser.jpg) | **10 // Laser Silhouette — Night Mist** | Core OLED | `top-right` |
| `11` | [`11-kitt-midnight-highway.jpg`](backgrounds/11-kitt-midnight-highway.jpg) | **11 // Highway Run — Afterburner** | Bespoke OLED | `top-right` |
| `12` | [`12-kitt-obsidian-mist.jpg`](backgrounds/12-kitt-obsidian-mist.jpg) | **12 // Obsidian Mist — Low Profile** | Bespoke OLED | `top-right` |
| `13` | [`13-kitt-scanner-macro.jpg`](backgrounds/13-kitt-scanner-macro.jpg) | **13 // Anamorphic Array — Scanner Macro** | Bespoke OLED | `bottom-right` |
| `14` | [`14-kitt-crimson-canyon.jpg`](backgrounds/14-kitt-crimson-canyon.jpg) | **14 // Crimson Canyon — Dusk Watch** | Bespoke OLED | `top-right` |
| `15` | [`15-kitt-rain-asphalt.jpg`](backgrounds/15-kitt-rain-asphalt.jpg) | **15 // Rain Slick — Underchassis Glow** | Bespoke OLED | `top-right` |

### Multi-Monitor Auto-Adjustment & Active Wallpaper Lifecycle Hooks
- **[`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh)** detects connected Hyprland outputs via `hyprctl monitors -j`, renders native-resolution plates into `~/.cache/knight-rider-kitt/wallpapers/<WxH>/` (16:9 from `3840×2160`; 21:9 ultrawide 1:1 from `backgrounds/ultrawide/`), and updates `~/.local/state/omarchy/per-monitor-backgrounds.json`.
- **[`hooks/theme-set`](hooks/theme-set)** (installed to `~/.config/omarchy/hooks/theme-set.d/96-knight-rider-kitt-adapt-wallpapers`) automatically invokes `omarchy-shell kitt-dash show` + multi-monitor wallpaper adaptation when activating `knight-rider-kitt`, and invokes `omarchy-shell kitt-dash hide` (halting the Python collector) the moment you switch away to any other theme.
- **[`hooks/bg-next`](hooks/bg-next)** (installed to `~/.config/omarchy/hooks/bg-next.d/96-knight-rider-kitt-adapt-wallpapers`) adapts each newly selected wallpaper across all connected monitors seamlessly.

---

## Full-Suite Components

### Lockscreen Suite (`hyprlock` + 3 QML Presets)
- **[`hyprlock.conf`](hyprlock.conf):** Pure `#000000` OLED backdrop, Carbon Dash card with Smoked Ruby hairline border, Scanner Red focus ring, and Console Silver clock.
- **3 Lockscreen Explorer QML Presets ([`lock-designs/`](lock-designs/))** — all bind to Lockscreen Explorer's real `Avatar` component (`lock.avatarUrl`) with automatic initials fallback:
  - [`KittScannerCard.qml`](lock-designs/KittScannerCard.qml) (`my-kittscannercard`) — Centered Carbon Dash security card with live sweeping red Larson scanner bar and glowing avatar ring.
  - [`KittVoidDash.qml`](lock-designs/KittVoidDash.qml) (`my-kittvoiddash`) — Minimalist pure `#000000` OLED void with centered geometric clock, 3-column red Voice Synthesis indicator, and hairline Scanner Red password bar.
  - [`KittSplitConsole.qml`](lock-designs/KittSplitConsole.qml) (`my-kittsplitconsole`) — Two-column cockpit split console divided by a razor-thin vertical Scanner Red beam.

### Two Custom Screensavers
- **[`screensaver/kitt-scanner.txt`](screensaver/kitt-scanner.txt)** *(Default)* — Sweeping anamorphic Larson scanner bar above `KNIGHT 2000 // K.I.T.T. OPERATIONS`.
- **[`screensaver/kitt-voicebox.txt`](screensaver/kitt-voicebox.txt)** *(Alternate)* — 3-column K.I.T.T. Voice Synthesis modulator with `AUTO / NORMAL / PURSUIT / SUPER PURSUIT` cockpit modes.

### Custom Cursor Pack — `KittScanner`
- Dual multi-size **XCursor** (`24`, `32`, `48` px — 24 shapes, 70 symlinks) + **native SVG Hyprcursor** (`24` `.hlc` archives) in [`cursors/KittScanner/`](cursors/KittScanner/) with declarative [`cursor.theme`](cursor.theme) and generator [`cursors/build-cursors.py`](cursors/build-cursors.py).

### Complete Companion Configs
- **Omarchy Shell & Waybar:** [`shell.toml`](shell.toml), [`waybar.css`](waybar.css), [`waybar/config.jsonc`](waybar/config.jsonc), [`waybar/style.css`](waybar/style.css)
- **Notifications & Launchers:** [`mako/config`](mako/config), [`rofi/knight-rider-kitt.rasi`](rofi/knight-rider-kitt.rasi), [`wofi/config`](wofi/config), [`wofi/style.css`](wofi/style.css)
- **Terminal & Monitoring:** [`fastfetch/config.jsonc`](fastfetch/config.jsonc), [`fastfetch/kitt-scanner.txt`](fastfetch/kitt-scanner.txt), [`btop.theme`](btop.theme), [`btop/knight-rider-kitt.theme`](btop/knight-rider-kitt.theme), [`starship/starship.toml`](starship/starship.toml)
- **Desktop Apps:** [`gtk.css`](gtk.css), [`strata.toml`](strata.toml), [`chromium.theme`](chromium.theme), [`icons.theme`](icons.theme), [`vencord.theme.css`](vencord.theme.css)

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-knight-rider-kitt
```

### Option 2: Manual Full-Suite Install (Includes Quickshell Active Wallpaper, `KittScanner` Cursors, 3 QML Lockscreens, Strata & Multi-Monitor Hooks)

```bash
git clone https://github.com/techaeris/omarchy-theme-knight-rider-kitt.git
cd omarchy-theme-knight-rider-kitt
./install.sh
omarchy theme set knight-rider-kitt
```

To switch between the 3 bundled Lockscreen Explorer QML presets at any time:

```bash
omarchy-shell lock setDesign my-kittscannercard
omarchy-shell lock setDesign my-kittvoiddash
omarchy-shell lock setDesign my-kittsplitconsole
```

---

## Credits & License

- **Theme Suite & Active Wallpaper Dashboard:** **TECHAERIS — FOUNDATION OLED EDITION** — designed, coded, packaged, and built by **Techaeris** for [Omarchy](https://omarchy.org/).
- **License:** Released under the **[MIT License](LICENSE)** — Copyright © 2026 Techaeris.
