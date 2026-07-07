#!/bin/zsh
set -euo pipefail

PATH=/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin
cd "${0:A:h}"

mode="${AI_PIXEL_MODE:-summary}"
cache_dir="${XDG_CACHE_HOME:-$HOME/Library/Caches}/ai-pixel-touchbar"
cache_file="$cache_dir/mtmr-${mode}.txt"
lock_dir="$cache_dir/refresh-${mode}.lock"
mkdir -p "$cache_dir"

refresh() {
  if mkdir "$lock_dir" 2>/dev/null; then
    trap 'rmdir "$lock_dir" 2>/dev/null || true' EXIT
    value="$(/usr/bin/python3 ./ai_pixel_touchbar.py show --mode "$mode" 2>/dev/null || true)"
    if [ -n "$value" ]; then
      printf '%s\n' "$value" > "$cache_file"
      printf '%s\n' "$value"
      return 0
    fi
    return 1
  fi
  return 1
}

if [ -s "$cache_file" ]; then
  cat "$cache_file"

  cache_mtime="$(stat -f %m "$cache_file" 2>/dev/null || printf 0)"
  now="$(date +%s)"
  if [ $(( now - cache_mtime )) -gt 45 ]; then
    ( refresh >/dev/null 2>&1 & )
  fi
  exit 0
fi

if value="$(refresh)"; then
  printf '%s\n' "$value"
  exit 0
fi

printf 'AI Pixel --\n'
( refresh >/dev/null 2>&1 & )
