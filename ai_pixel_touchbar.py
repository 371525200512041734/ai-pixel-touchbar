#!/usr/bin/env python3
"""Fetch Pixel API account stats for Touch Bar widgets."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


DEFAULT_BASE_URL = "https://ai-pixel.online"
KEYCHAIN_SERVICE = "ai-pixel-touchbar"
KEYCHAIN_ACCOUNT = "tokens"
TIMEOUT_SECONDS = 20


class PixelError(RuntimeError):
    pass


@dataclass
class TokenBundle:
    access_token: str
    refresh_token: str | None = None
    expires_at: int | None = None

    @classmethod
    def from_json(cls, raw: str) -> "TokenBundle":
        data = json.loads(raw)
        token = data.get("access_token") or data.get("auth_token") or data.get("token")
        if not token:
            raise PixelError("Keychain item does not contain an access token.")
        return cls(
            access_token=token,
            refresh_token=data.get("refresh_token"),
            expires_at=data.get("expires_at"),
        )

    def to_json(self) -> str:
        return json.dumps(
            {
                "access_token": self.access_token,
                "refresh_token": self.refresh_token,
                "expires_at": self.expires_at,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )


def api_url(path: str, base_url: str) -> str:
    return f"{base_url.rstrip('/')}/api/v1{path}"


def request_json(
    method: str,
    url: str,
    *,
    token: str | None = None,
    body: dict[str, Any] | None = None,
    params: dict[str, str] | None = None,
) -> Any:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"

    data = None
    headers = {
        "Accept": "application/json",
        "Accept-Language": "zh",
        "User-Agent": "ai-pixel-touchbar/1.0",
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            payload = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise PixelError(f"HTTP {exc.code}: {detail[:300]}") from exc
    except urllib.error.URLError as exc:
        raise PixelError(f"Network error: {exc.reason}") from exc

    try:
        parsed = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise PixelError(f"Unexpected non-JSON response: {payload[:200]}") from exc

    if isinstance(parsed, dict) and "code" in parsed:
        if parsed.get("code") == 0:
            return parsed.get("data")
        message = parsed.get("message") or parsed.get("detail") or parsed.get("code")
        raise PixelError(str(message))
    return parsed


def read_keychain(service: str = KEYCHAIN_SERVICE, account: str = KEYCHAIN_ACCOUNT) -> str | None:
    result = subprocess.run(
        ["security", "find-generic-password", "-s", service, "-a", account, "-w"],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def write_keychain(secret: str, service: str = KEYCHAIN_SERVICE, account: str = KEYCHAIN_ACCOUNT) -> None:
    subprocess.run(
        [
            "security",
            "add-generic-password",
            "-U",
            "-s",
            service,
            "-a",
            account,
            "-w",
            secret,
        ],
        check=True,
    )


def delete_keychain(service: str = KEYCHAIN_SERVICE, account: str = KEYCHAIN_ACCOUNT) -> None:
    subprocess.run(
        ["security", "delete-generic-password", "-s", service, "-a", account],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )


def token_from_environment() -> TokenBundle | None:
    access_token = os.environ.get("AI_PIXEL_TOKEN") or os.environ.get("AI_PIXEL_AUTH_TOKEN")
    if access_token:
        return TokenBundle(
            access_token=access_token,
            refresh_token=os.environ.get("AI_PIXEL_REFRESH_TOKEN"),
        )
    raw_bundle = os.environ.get("AI_PIXEL_TOKEN_JSON")
    if raw_bundle:
        return TokenBundle.from_json(raw_bundle)
    return None


def load_tokens() -> TokenBundle:
    env_tokens = token_from_environment()
    if env_tokens:
        return env_tokens

    raw = read_keychain()
    if not raw:
        raise PixelError("Not logged in. Run: ./ai_pixel_touchbar.py login")
    return TokenBundle.from_json(raw)


def save_tokens(bundle: TokenBundle) -> None:
    write_keychain(bundle.to_json())


def maybe_refresh_tokens(bundle: TokenBundle, base_url: str, *, force: bool = False) -> TokenBundle:
    if not bundle.refresh_token:
        return bundle

    expires_at = bundle.expires_at or 0
    should_refresh = force or (expires_at and expires_at - int(time.time()) < 120)
    if not should_refresh:
        return bundle

    data = request_json(
        "POST",
        api_url("/auth/refresh", base_url),
        body={"refresh_token": bundle.refresh_token},
    )
    refreshed = TokenBundle(
        access_token=data["access_token"],
        refresh_token=data.get("refresh_token") or bundle.refresh_token,
        expires_at=int(time.time()) + int(data.get("expires_in") or 0)
        if data.get("expires_in")
        else None,
    )
    save_tokens(refreshed)
    return refreshed


def public_settings(base_url: str) -> dict[str, Any]:
    return request_json("GET", api_url("/settings/public", base_url))


def login(args: argparse.Namespace) -> None:
    email = args.email or input("Email: ").strip()
    password = args.password or getpass.getpass("Password: ")
    settings = public_settings(args.base_url)
    body: dict[str, Any] = {"email": email, "password": password}
    revision = settings.get("login_agreement_revision")
    if settings.get("login_agreement_enabled") and revision:
        body["login_agreement_revision"] = revision

    data = request_json("POST", api_url("/auth/login", args.base_url), body=body)
    if data.get("requires_2fa"):
        code = args.totp or input("2FA code: ").strip()
        data = request_json(
            "POST",
            api_url("/auth/login/2fa", args.base_url),
            body={
                "temp_token": data["temp_token"],
                "totp_code": code,
                **({"login_agreement_revision": revision} if revision else {}),
            },
        )

    bundle = TokenBundle(
        access_token=data["access_token"],
        refresh_token=data.get("refresh_token"),
        expires_at=int(time.time()) + int(data.get("expires_in") or 0)
        if data.get("expires_in")
        else None,
    )
    save_tokens(bundle)
    print("Logged in. Token saved to macOS Keychain.")


def set_token(args: argparse.Namespace) -> None:
    token = args.token or getpass.getpass("Access token: ")
    bundle = TokenBundle(
        access_token=token.strip(),
        refresh_token=args.refresh_token.strip() if args.refresh_token else None,
    )
    save_tokens(bundle)
    print("Token saved to macOS Keychain.")


def authenticated_get(path: str, base_url: str, bundle: TokenBundle) -> tuple[Any, TokenBundle]:
    try:
        data = request_json(
            "GET",
            api_url(path, base_url),
            token=bundle.access_token,
            params={"timezone": local_timezone()},
        )
        return data, bundle
    except PixelError as exc:
        if "401" not in str(exc) and "UNAUTHORIZED" not in str(exc).upper():
            raise
        refreshed = maybe_refresh_tokens(bundle, base_url, force=True)
        data = request_json(
            "GET",
            api_url(path, base_url),
            token=refreshed.access_token,
            params={"timezone": local_timezone()},
        )
        return data, refreshed


def dashboard_stats(base_url: str) -> dict[str, Any]:
    bundle = maybe_refresh_tokens(load_tokens(), base_url)
    stats, bundle = authenticated_get("/usage/dashboard/stats", base_url, bundle)
    profile, _ = authenticated_get("/auth/me", base_url, bundle)
    if isinstance(profile, dict) and "balance" in profile:
        stats["balance"] = profile["balance"]
    if isinstance(profile, dict) and "points_balance" in profile:
        stats["points_balance"] = profile["points_balance"]
    return stats


def local_timezone() -> str:
    if os.environ.get("TZ"):
        return os.environ["TZ"]
    result = subprocess.run(
        ["systemsetup", "-gettimezone"],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode == 0 and ":" in result.stdout:
        return result.stdout.split(":", 1)[1].strip() or "Asia/Shanghai"
    return "Asia/Shanghai"


def compact_number(value: Any) -> str:
    try:
        number = float(value or 0)
    except (TypeError, ValueError):
        return "0"
    for suffix, threshold in (("B", 1_000_000_000), ("M", 1_000_000), ("K", 1_000)):
        if abs(number) >= threshold:
            return f"{number / threshold:.1f}{suffix}"
    return str(int(number))


def money(value: Any, digits: int = 2) -> str:
    try:
        return f"${float(value or 0):.{digits}f}"
    except (TypeError, ValueError):
        return "$0.00"


def format_touchbar(stats: dict[str, Any], mode: str) -> str:
    balance = money(stats.get("balance"), 2)
    today_tokens = compact_number(stats.get("today_tokens"))
    total_tokens = compact_number(stats.get("total_tokens"))
    today_cost = money(stats.get("today_actual_cost"), 4)
    today_requests = compact_number(stats.get("today_requests"))

    if mode == "balance":
        return f"余额 {balance}"
    if mode == "tokens":
        return f"今日 {today_tokens} tok"
    if mode == "cost":
        return f"今日 {today_cost}"
    if mode == "requests":
        return f"请求 {today_requests}"
    return f"余额 {balance} · 今日 {today_tokens} tok"


def show(args: argparse.Namespace) -> None:
    stats = dashboard_stats(args.base_url)
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    else:
        print(format_touchbar(stats, args.mode))


def logout(_: argparse.Namespace) -> None:
    delete_keychain()
    print("Removed ai-pixel-touchbar token from Keychain.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=os.environ.get("AI_PIXEL_BASE_URL", DEFAULT_BASE_URL))
    sub = parser.add_subparsers(dest="command", required=True)

    login_parser = sub.add_parser("login", help="Log in and save tokens to macOS Keychain")
    login_parser.add_argument("--email")
    login_parser.add_argument("--password")
    login_parser.add_argument("--totp")
    login_parser.set_defaults(func=login)

    token_parser = sub.add_parser("set-token", help="Save an existing access token to Keychain")
    token_parser.add_argument("token", nargs="?")
    token_parser.add_argument("--refresh-token")
    token_parser.set_defaults(func=set_token)

    show_parser = sub.add_parser("show", help="Print a short Touch Bar status line")
    show_parser.add_argument(
        "--mode",
        choices=["summary", "balance", "tokens", "cost", "requests"],
        default=os.environ.get("AI_PIXEL_MODE", "summary"),
    )
    show_parser.add_argument("--json", action="store_true")
    show_parser.set_defaults(func=show)

    logout_parser = sub.add_parser("logout", help="Remove saved tokens from Keychain")
    logout_parser.set_defaults(func=logout)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
        return 0
    except PixelError as exc:
        print(f"Pixel API: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
