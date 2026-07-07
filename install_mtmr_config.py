#!/usr/bin/env python3
"""Install an MTMR preset for the Pixel API Touch Bar widget."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    config_path = Path.home() / "Library/Application Support/MTMR/items.json"
    cache_file = Path.home() / "Library/Caches/ai-pixel-touchbar/mtmr-summary.txt"
    display_command = f'/bin/cat "{cache_file}" 2>/dev/null || /bin/echo "AI Pixel --"'

    items = [
        {"type": "escape", "width": 64, "align": "left"},
        {
            "type": "shellScriptTitledButton",
            "source": {"inline": display_command},
            "refreshInterval": 60,
            "width": 245,
            "align": "left",
            "bordered": True,
        },
        {"type": "staticButton", "title": "AI Pixel", "width": 78, "align": "left", "bordered": False},
        {"type": "brightnessDown", "width": 32, "bordered": False, "align": "right"},
        {"type": "brightnessUp", "width": 32, "bordered": False, "align": "right"},
        {"type": "volumeDown", "width": 32, "bordered": False, "align": "right"},
        {"type": "volumeUp", "width": 32, "bordered": False, "align": "right"},
        {"type": "battery", "align": "right", "bordered": False},
        {"type": "timeButton", "formatTemplate": "HH:mm", "align": "right", "bordered": False},
    ]

    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Installed MTMR preset: {config_path}")
    print("Install the background refresher with: ./install_launch_agent.py")
    print("Restart MTMR or run: open -a MTMR")


if __name__ == "__main__":
    main()
