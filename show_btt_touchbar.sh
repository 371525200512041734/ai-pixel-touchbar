#!/bin/zsh
set -euo pipefail

osascript -e 'tell application "BetterTouchTool" to trigger_action "{\"BTTPredefinedActionType\":282}"' >/dev/null
osascript -e 'tell application "BetterTouchTool" to refresh_widget "Pixel API 余额"' >/dev/null 2>&1 || true
