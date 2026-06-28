# Pixel API Touch Bar

Show your [AI Pixel](https://ai-pixel.online/store) account balance and token usage on a MacBook Touch Bar.

The CLI talks to `https://ai-pixel.online/api/v1`, formats the result into a compact one-line status, and stores login tokens in macOS Keychain.

```text
余额 $12.34 · 今日 8.2K tok
```

## Features

- Shows balance, daily token usage, cost, or request count.
- Saves access and refresh tokens in macOS Keychain, not in project files.
- Works as a plain terminal command.
- Includes an MTMR preset for Touch Bar display.
- Includes a BetterTouchTool installer as an optional fallback.

## Requirements

- macOS with Touch Bar.
- Python 3 from macOS or Homebrew.
- Optional: [MTMR](https://mtmr.app/) for Touch Bar display.

## Login

```bash
chmod +x ./ai_pixel_touchbar.py ./touchbar.sh ./mtmr_ai_pixel.sh ./install_mtmr_config.py
./ai_pixel_touchbar.py login
```

Tokens are saved to macOS Keychain with service name `ai-pixel-touchbar`.

You can also save an existing browser token manually:

```bash
./ai_pixel_touchbar.py set-token "your_auth_token"
```

## Test

```bash
./touchbar.sh
./ai_pixel_touchbar.py show --mode balance
./ai_pixel_touchbar.py show --mode tokens
./ai_pixel_touchbar.py show --json
```

Available modes:

```text
summary, balance, tokens, cost, requests
```

## MTMR Setup

Install MTMR:

```bash
brew install --cask mtmr
```

Generate the MTMR preset:

```bash
./install_mtmr_config.py
open -a MTMR
```

The preset is written to:

```text
~/Library/Application Support/MTMR/items.json
```

MTMR refreshes `mtmr_ai_pixel.sh` every 60 seconds.

If macOS blocks MTMR on first launch, open it once from Finder or run:

```bash
xattr -dr com.apple.quarantine /Applications/MTMR.app
open -a MTMR
```

## BetterTouchTool Fallback

BetterTouchTool is not required, but an installer is included:

```bash
./install_btt_touchbar_widget.js
./show_btt_touchbar.sh
```

The widget is named `Pixel API 余额`.

## Restore Native Touch Bar

If a Touch Bar customization app leaves the Touch Bar black, try:

```bash
./restore_native_touchbar.sh
```

If it is still black after the script runs, restart macOS once.

## Logout

```bash
./ai_pixel_touchbar.py logout
```

## License

MIT
