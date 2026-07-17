#!/usr/bin/env python3
"""Install the background cache refresher used by the MTMR preset."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape


LABEL = "com.doramiy.ai-pixel-touchbar-refresh"


def main() -> None:
    repo_dir = Path(__file__).resolve().parent
    runtime_dir = Path.home() / ".local/share/ai-pixel-touchbar"
    wrapper_path = Path.home() / ".local/bin/ai-pixel-touchbar-refresh"
    plist_path = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
    log_path = Path.home() / "Library/Logs"

    runtime_dir.mkdir(parents=True, exist_ok=True)
    wrapper_path.parent.mkdir(parents=True, exist_ok=True)
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.mkdir(parents=True, exist_ok=True)
    shutil.copy2(repo_dir / "ai_pixel_touchbar.py", runtime_dir / "ai_pixel_touchbar.py")

    wrapper_path.write_text(
        "#!/bin/zsh\n"
        "set -euo pipefail\n"
        "PATH=/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin\n"
        f'export AI_PIXEL_TOUCHBAR_DIR="{runtime_dir}"\n'
        'cache_dir="$HOME/Library/Caches/ai-pixel-touchbar"\n'
        'cache_file="$cache_dir/mtmr-summary.txt"\n'
        'mkdir -p "$cache_dir"\n'
        'value="$(cd "$AI_PIXEL_TOUCHBAR_DIR" && /usr/bin/python3 ./ai_pixel_touchbar.py show --mode summary 2>/dev/null || true)"\n'
        'if [ -n "$value" ]; then\n'
        '  printf "%s\\n" "$value" > "$cache_file"\n'
        '  printf "%s\\n" "$value"\n'
        'elif [ -s "$cache_file" ]; then\n'
        '  cat "$cache_file"\n'
        'else\n'
        '  printf "AI Pixel --\\n"\n'
        "fi\n",
        encoding="utf-8",
    )
    wrapper_path.chmod(0o755)

    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>{LABEL}</string>
  <key>ProgramArguments</key>
  <array>
    <string>{escape(str(wrapper_path))}</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>AI_PIXEL_TOUCHBAR_DIR</key>
    <string>{escape(str(runtime_dir))}</string>
  </dict>
  <key>StartInterval</key>
  <integer>60</integer>
  <key>RunAtLoad</key>
  <true/>
  <key>StandardOutPath</key>
  <string>/dev/null</string>
  <key>StandardErrorPath</key>
  <string>{escape(str(log_path / "ai-pixel-touchbar-refresh.err.log"))}</string>
</dict>
</plist>
"""

    plist_path.write_text(content, encoding="utf-8")

    gui_domain = f"gui/{os.getuid()}"
    subprocess.run(["launchctl", "bootout", gui_domain, str(plist_path)], check=False, capture_output=True)
    subprocess.run(["launchctl", "bootstrap", gui_domain, str(plist_path)], check=True)
    subprocess.run(["launchctl", "kickstart", "-k", f"{gui_domain}/{LABEL}"], check=True)

    print(f"Installed LaunchAgent: {plist_path}")
    print(f"Installed wrapper: {wrapper_path}")
    print(f"Installed runtime: {runtime_dir}")
    print("Cache refresh interval: 60 seconds")


if __name__ == "__main__":
    main()
