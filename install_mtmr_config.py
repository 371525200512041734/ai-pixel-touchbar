#!/usr/bin/env python3
"""Install an MTMR preset for the Pixel API Touch Bar widget."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    repo_dir = Path(__file__).resolve().parent
    script_path = repo_dir / "mtmr_ai_pixel.sh"
    config_path = Path.home() / "Library/Application Support/MTMR/items.json"

    items = [
        {"type": "escape", "width": 64, "align": "left"},
        {
            "type": "shellScriptTitledButton",
            "source": {"filePath": str(script_path)},
            "refreshInterval": 60,
            "width": 245,
            "align": "left",
            "bordered": True,
            "action": "shellScript",
            "executablePath": "/usr/bin/open",
            "shellArguments": ["-a", "Terminal", str(repo_dir / "touchbar.sh")],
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
    print("Restart MTMR or run: open -a MTMR")


if __name__ == "__main__":
    main()
