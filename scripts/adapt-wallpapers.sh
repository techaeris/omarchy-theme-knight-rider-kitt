#!/usr/bin/env bash
# Multi-Monitor Auto-Adjustment & Native Resolution Wallpaper Adapter
# for Knight Rider — K.I.T.T. (`knight-rider-kitt`)
#
# Dynamically detects connected Hyprland monitors via `hyprctl monitors -j`
# (Dell XPS 16 internal display, DP-5 2560x1440 16:9, DP-7 5120x2160 21:9
# Ultrawide, etc.), renders un-cropped, un-blurred Foundation OLED wallpapers
# into `~/.cache/knight-rider-kitt/wallpapers/<WxH>/` on pure #000000 void,
# and updates `~/.local/state/omarchy/per-monitor-backgrounds.json`.

set -euo pipefail

THEME_SLUG="knight-rider-kitt"
CACHE_ROOT="$HOME/.cache/${THEME_SLUG}/wallpapers"
STATE_DIR="$HOME/.local/state/omarchy"
PER_MONITOR_MAP="$STATE_DIR/per-monitor-backgrounds.json"
LOCK_FILE="${XDG_RUNTIME_DIR:-/tmp}/${THEME_SLUG}-adapt-wallpapers.lock"
PRECACHE_LOCK="${XDG_RUNTIME_DIR:-/tmp}/${THEME_SLUG}-adapt-precache.lock"
ADAPT_VERSION="${THEME_SLUG}-foundation-oled-v1"

VERBOSE=0
ALL_PLATES=0
NO_PRECACHE=0
FORCE=0
IMAGE_ARG=""

usage() {
  cat <<'EOF'
Usage: adapt-wallpapers.sh [OPTIONS]

Options:
  --image <path>    Adapt a specific wallpaper image instead of the active background
  --all             Adapt all wallpapers in the theme synchronously
  --no-precache     Skip background pre-caching of remaining theme wallpapers
  --force           Re-render cached images even if signatures match
  -v, --verbose     Print per-monitor adaptation details
  -h, --help        Show this help message
EOF
}

log() {
  (( VERBOSE )) && printf '[knight-rider-kitt-adapt] %s\n' "$*"
  return 0
}

warn() {
  printf '[knight-rider-kitt-adapt] %s\n' "$*" >&2
}

is_image_path() {
  local lower="${1,,}"
  [[ "$lower" =~ \.(jpg|jpeg|png|webp)$ ]]
}

resolve_active_theme() {
  local name=""
  if [[ -f "$STATE_DIR/current/theme.name" ]]; then
    name="$(tr -d '\r\n' <"$STATE_DIR/current/theme.name")"
  fi
  printf '%s\n' "$name"
}

resolve_bg_dir() {
  local cand
  for cand in \
    "$HOME/.config/omarchy/themes/${THEME_SLUG}/backgrounds" \
    "$STATE_DIR/current/theme/backgrounds" \
    "$HOME/Projects/omarchy-theme-${THEME_SLUG}/backgrounds"; do
    if [[ -d "$cand" ]]; then
      printf '%s\n' "$cand"
      return 0
    fi
  done
  return 1
}

resolve_current_wallpaper() {
  local candidate=""
  if [[ -n "$IMAGE_ARG" ]]; then
    candidate="$(realpath -e -- "$IMAGE_ARG" 2>/dev/null || true)"
  else
    local link
    for link in \
      "$STATE_DIR/current/background" \
      "$HOME/.config/omarchy/current/background"; do
      if [[ -e "$link" ]]; then
        candidate="$(realpath -e -- "$link" 2>/dev/null || true)"
        [[ -n "$candidate" ]] && break
      fi
    done
  fi
  [[ -f "$candidate" ]] || return 1
  [[ "$candidate" == *"/background-transitions/"* ]] && return 1
  printf '%s\n' "$candidate"
}

adapt_one_image() {
  local src="$1"
  local target_w="$2"
  local target_h="$3"

  local mon_dir="$CACHE_ROOT/${target_w}x${target_h}"
  mkdir -p "$mon_dir"

  local base cached_path sig_file expected_sig current_sig
  base="$(basename -- "$src")"
  cached_path="$mon_dir/$base"
  sig_file="$mon_dir/.${base}.sig"

  local uw_src=""
  local cand
  for cand in \
    "$(dirname -- "$src")/ultrawide/$base" \
    "$HOME/.config/omarchy/themes/${THEME_SLUG}/backgrounds/ultrawide/$base" \
    "$HOME/Projects/omarchy-theme-${THEME_SLUG}/backgrounds/ultrawide/$base"; do
    if [[ -f "$cand" ]]; then
      uw_src="$cand"
      break
    fi
  done

  local dims src_w src_h
  dims="$(magick identify -ping -format '%w %h' -- "$src" 2>/dev/null || true)"
  read -r src_w src_h <<<"$dims"
  [[ -n "${src_w:-}" && -n "${src_h:-}" && "$src_w" -gt 0 && "$src_h" -gt 0 ]] || return 1

  local is_ultrawide
  is_ultrawide="$(awk -v sw="$src_w" -v sh="$src_h" -v mw="$target_w" -v mh="$target_h" \
    'BEGIN { print ((mw / mh) > (sw / sh) + 0.08) ? 1 : 0 }')"

  local effective_src="$src"
  if (( is_ultrawide )) && [[ -n "$uw_src" ]]; then
    effective_src="$uw_src"
  fi

  expected_sig="$(stat -Lc '%Y:%s' -- "$effective_src" 2>/dev/null || echo '0:0')|${target_w}x${target_h}|${ADAPT_VERSION}"
  current_sig="$(cat "$sig_file" 2>/dev/null || true)"

  if (( ! FORCE )) && [[ -f "$cached_path" && "$current_sig" == "$expected_sig" ]]; then
    ADAPT_RESULT="$cached_path"
    return 0
  fi

  local tmp_path="$mon_dir/.tmp.$$.${base}"
  local ext="${effective_src##*.}"
  ext="${ext,,}"

  local -a quality_args=()
  if [[ "$ext" == "jpg" || "$ext" == "jpeg" ]]; then
    quality_args=(-sampling-factor 4:4:4 -quality 95)
  elif [[ "$ext" == "webp" ]]; then
    quality_args=(-quality 90)
  fi

  if (( is_ultrawide )) && [[ -n "$uw_src" ]]; then
    local uw_dims uw_w uw_h
    uw_dims="$(magick identify -ping -format '%w %h' -- "$uw_src" 2>/dev/null || true)"
    read -r uw_w uw_h <<<"$uw_dims"
    if (( uw_w == target_w && uw_h == target_h )); then
      cp -f "$uw_src" "$tmp_path"
    else
      magick "$uw_src" \
        -filter Lanczos -resize "${target_w}x${target_h}" \
        -background '#000000' -gravity center -extent "${target_w}x${target_h}" \
        -unsharp 0x0.45+0.35+0.02 \
        -strip "${quality_args[@]}" \
        "$tmp_path"
    fi
  elif (( is_ultrawide )); then
    magick "$src" \
      -filter Lanczos -resize "${target_w}x${target_h}" \
      -background '#000000' -gravity center -extent "${target_w}x${target_h}" \
      -unsharp 0x0.45+0.35+0.02 \
      -strip "${quality_args[@]}" \
      "$tmp_path"
  else
    if (( src_w == target_w && src_h == target_h )); then
      cp -f "$src" "$tmp_path"
    else
      magick "$src" \
        -filter Lanczos -resize "${target_w}x${target_h}" \
        -background '#000000' -gravity center -extent "${target_w}x${target_h}" \
        -unsharp 0x0.45+0.35+0.02 \
        -strip "${quality_args[@]}" \
        "$tmp_path"
    fi
  fi

  mv -f "$tmp_path" "$cached_path"
  printf '%s\n' "$expected_sig" >"$sig_file"
  ADAPT_RESULT="$cached_path"
  log "Rendered ${target_w}x${target_h} -> $cached_path"
  return 0
}

collect_common_files_json() {
  local monitors_obj="$1"
  local -a dirs=()
  while IFS= read -r d; do
    [[ -n "$d" && -d "$d" ]] && dirs+=("$d")
  done < <(jq -r '.[].dir' <<<"$monitors_obj" | sort -u)

  if (( ${#dirs[@]} == 0 )); then
    printf '[]\n'
    return 0
  fi

  local common
  common="$(find "${dirs[0]}" -maxdepth 1 \( -type f -o -type l \) ! -name '.*' -printf '%f\n' | sort)"
  local idx
  for (( idx = 1; idx < ${#dirs[@]}; idx++ )); do
    local other
    other="$(find "${dirs[$idx]}" -maxdepth 1 \( -type f -o -type l \) ! -name '.*' -printf '%f\n' | sort)"
    common="$(comm -12 <(printf '%s\n' "$common") <(printf '%s\n' "$other"))"
  done

  if [[ -z "$common" ]]; then
    printf '[]\n'
  else
    printf '%s\n' "$common" | sed '/^$/d' | jq -R . | jq -s .
  fi
}

write_per_monitor_map() {
  local monitors_obj="$1"
  local files_json="$2"

  mkdir -p "$STATE_DIR"
  local tmp_map="$STATE_DIR/.per-monitor-backgrounds.json.tmp.$$"
  jq -n \
    --arg theme "$THEME_SLUG" \
    --argjson monitors "$monitors_obj" \
    --argjson files "$files_json" \
    '{theme: $theme, monitors: $monitors, files: $files}' >"$tmp_map"
  mv -f "$tmp_map" "$PER_MONITOR_MAP"

  if command -v omarchy-shell >/dev/null 2>&1; then
    omarchy-shell background reloadPerMonitorMap >/dev/null 2>&1 || true
  fi
  log "Updated $PER_MONITOR_MAP"
}

run_adaptation() {
  local target_mode="$1"
  local monitors_json="$2"
  local active_src="$3"

  local bg_dir
  bg_dir="$(resolve_bg_dir)" || return 0

  local -a sources=()
  if [[ "$target_mode" == "active" && -n "$active_src" ]]; then
    sources=("$active_src")
  else
    while IFS= read -r f; do
      is_image_path "$f" && sources+=("$f")
    done < <(find "$bg_dir" -maxdepth 1 -type f ! -name '.*' | sort)
  fi
  (( ${#sources[@]} > 0 )) || return 0

  local monitors_obj="{}"
  local src mon_name mon_w mon_h mon_transform eff_w eff_h res mon_dir
  for src in "${sources[@]}"; do
    while IFS=$'\t' read -r mon_name mon_w mon_h mon_transform; do
      [[ -n "$mon_name" ]] || continue
      eff_w="$mon_w"
      eff_h="$mon_h"
      (( mon_transform % 2 == 1 )) && { eff_w="$mon_h"; eff_h="$mon_w"; }
      (( eff_w > 0 && eff_h > 0 )) || continue
      res="${eff_w}x${eff_h}"
      mon_dir="$CACHE_ROOT/$res"

      if adapt_one_image "$src" "$eff_w" "$eff_h"; then
        monitors_obj="$(jq -cn --argjson obj "$monitors_obj" --arg k "$mon_name" --arg r "$res" --arg d "$mon_dir" \
          '$obj + {($k): {resolution: $r, dir: $d}}')"
      fi
    done < <(jq -r '.[] | select(.disabled != true) | [.name, .width, .height, (.transform // 0)] | @tsv' <<<"$monitors_json")
  done

  local active_now
  active_now="$(resolve_active_theme)"
  if [[ "$active_now" == "$THEME_SLUG" ]]; then
    local files_json
    files_json="$(collect_common_files_json "$monitors_obj")"
    write_per_monitor_map "$monitors_obj" "$files_json"
  fi
}

main() {
  while (( $# > 0 )); do
    case "$1" in
      --image)
        [[ $# -ge 2 ]] || { warn "--image requires a path"; exit 1; }
        IMAGE_ARG="$2"
        shift 2
        ;;
      --all)
        ALL_PLATES=1
        shift
        ;;
      --no-precache)
        NO_PRECACHE=1
        shift
        ;;
      --force)
        FORCE=1
        shift
        ;;
      -v|--verbose)
        VERBOSE=1
        shift
        ;;
      -h|--help)
        usage
        exit 0
        ;;
      *)
        warn "Unknown argument: $1"
        exit 1
        ;;
    esac
  done

  command -v hyprctl >/dev/null 2>&1 || exit 0
  command -v jq >/dev/null 2>&1 || exit 0
  command -v magick >/dev/null 2>&1 || exit 0

  local monitors_json
  monitors_json="$(hyprctl monitors -j 2>/dev/null || true)"
  [[ -n "$monitors_json" && "$monitors_json" != "[]" ]] || exit 0

  exec 9>"$LOCK_FILE"
  flock -x 9

  if (( ALL_PLATES )); then
    run_adaptation "all" "$monitors_json" ""
    exit 0
  fi

  local active_src=""
  active_src="$(resolve_current_wallpaper || true)"
  if [[ -n "$active_src" ]]; then
    run_adaptation "active" "$monitors_json" "$active_src"
  else
    run_adaptation "all" "$monitors_json" ""
  fi

  if (( ! NO_PRECACHE )); then
    (
      exec 8>"$PRECACHE_LOCK"
      flock -n 8 || exit 0
      run_adaptation "all" "$monitors_json" ""
    ) >/dev/null 2>&1 &
    disown || true
  fi
}

main "$@"
