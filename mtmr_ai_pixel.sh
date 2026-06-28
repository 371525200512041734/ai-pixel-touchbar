#!/bin/zsh
set -euo pipefail

PATH=/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin
cd "${0:A:h}"

mode="${AI_PIXEL_MODE:-summary}"
/usr/bin/python3 ./ai_pixel_touchbar.py show --mode "$mode"
