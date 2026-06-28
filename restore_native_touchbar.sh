#!/bin/zsh
set -euo pipefail

PATH=/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin

uid="$(id -u)"
backup_dir="$HOME/Desktop/touchbar-btt-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup_dir"

osascript -e 'tell application "BetterTouchTool" to quit' 2>/dev/null || true
killall BetterTouchTool 2>/dev/null || true

for path in \
  "$HOME/Library/Preferences/com.hegenberg.BetterTouchTool.plist" \
  "$HOME/Library/Application Support/BetterTouchTool" \
  "$HOME/Library/Application Support/BetterTouchTool.migratedToSQLLite"; do
  if [ -e "$path" ]; then
    mv "$path" "$backup_dir/${path##*/}"
  fi
done

defaults delete com.apple.touchbar.agent 2>/dev/null || true
defaults delete com.apple.controlstrip 2>/dev/null || true
defaults write com.apple.touchbar.agent PresentationModeGlobal -string appWithControlStrip
defaults write com.apple.touchbar.agent PresentationModeFnModes -dict functionKeys -string functionKeys

killall cfprefsd 2>/dev/null || true
killall ControlStrip 2>/dev/null || true
killall SpacesTouchBarAgent 2>/dev/null || true
killall Dock 2>/dev/null || true

if osascript -e 'return "ok"' >/dev/null 2>&1; then
  osascript <<'APPLESCRIPT' || true
do shell script "/usr/bin/pkill -9 -x TouchBarServer 2>/dev/null || true; /usr/bin/pkill -9 -x UserEventAgent 2>/dev/null || true" with administrator privileges
APPLESCRIPT
fi

sleep 4
launchctl kickstart -k "gui/$uid/com.apple.SpacesTouchBarAgent.app" 2>/dev/null || true

echo "Native Touch Bar reset attempted."
echo "BTT backup: $backup_dir"
echo "If the Touch Bar is still black, restart macOS once."
