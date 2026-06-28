#!/bin/zsh
set -euo pipefail

cd "$(dirname "$0")"
/usr/bin/python3 ./ai_pixel_touchbar.py show --mode "${AI_PIXEL_MODE:-summary}"
