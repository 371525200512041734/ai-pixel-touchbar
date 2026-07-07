#!/bin/zsh
set -euo pipefail

PATH=/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin
repo_dir="${AI_PIXEL_TOUCHBAR_DIR:-${0:A:h}}"
mode="${AI_PIXEL_MODE:-summary}"
cache_dir="${XDG_CACHE_HOME:-$HOME/Library/Caches}/ai-pixel-touchbar"
cache_file="$cache_dir/mtmr-${mode}.txt"

mkdir -p "$cache_dir"
value="$(cd "$repo_dir" && /usr/bin/python3 ./ai_pixel_touchbar.py show --mode "$mode" 2>/dev/null || true)"

if [ -n "$value" ]; then
  printf '%s\n' "$value" > "$cache_file"
  printf '%s\n' "$value"
elif [ -s "$cache_file" ]; then
  cat "$cache_file"
else
  printf 'AI Pixel --\n'
fi
