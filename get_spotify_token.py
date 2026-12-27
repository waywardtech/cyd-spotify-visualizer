#!/usr/bin/env python3
"""Authorize a personal CYD Visualizer and create an untracked Arduino header."""
import base64
import getpass
import json
import os
from pathlib import Path
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

REDIRECT_URI = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-currently-playing user-read-playback-state"
HEADER = Path(__file__).resolve().with_name("secrets.h")


def authorization_url(client_id, state):
    query = urllib.parse.urlencode({
        "client_id": client_id, "response_type": "code",
        "redirect_uri": REDIRECT_URI, "scope": SCOPES, "state": state,
    })
    return "https://accounts.spotify.com/authorize?" + query


def callback_code(url, state):
    parsed = urllib.parse.urlsplit(url)
    if parsed._replace(query="").geturl() != REDIRECT_URI:
        raise ValueError("Unexpected redirect address")
    params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    if params.get("state") != [state] or "error" in params:
        raise ValueError("Authorization denied or state mismatch")
    codes = params.get("code", [])
    if len(codes) != 1 or not codes[0].strip():
        raise ValueError("Expected one authorization code")
    return codes[0]


def exchange(client_id, secret, code):
    auth = base64.b64encode(f"{client_id}:{secret}".encode()).decode()
    data = urllib.parse.urlencode({
        "grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT_URI,
    }).encode()
    request = urllib.request.Request(
        "https://accounts.spotify.com/api/token", data=data,
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.load(response)
        token = payload.get('refresh_token') if isinstance(payload, dict) else None
    if not isinstance(token, str) or not token.strip():
        raise ValueError("Missing refresh token")
    return token


def write_header(path, client_id, secret, token):
    fields = {"CLIENT_ID": client_id, "CLIENT_SECRET": secret, "REFRESH_TOKEN": token}
    if not all(value and value.isascii() and value.isprintable() for value in fields.values()):
        raise ValueError("Invalid credentials")
    body = "#pragma once\n" + "".join(
        f"#define {name} {json.dumps(value)}\n" for name, value in fields.items()
    )
    with open(path, "x", encoding="ascii", opener=lambda p, flags: os.open(p, flags, 0o600)) as f:
        f.write(body)


def main():
    if HEADER.exists():
        print("secrets.h already exists. Move it outside the project before regenerating.")
        return 1
    print(f"Register {REDIRECT_URI} in your Spotify app settings.")
    client_id = input("Client ID: ").strip()
    secret = getpass.getpass("Client secret: ").strip()
    if not client_id or not secret:
        print("Both fields are required.")
        return 1
    state = secrets.token_urlsafe(32)
    url = authorization_url(client_id, state)
    print("Authorize in your browser. The callback page may fail to load.")
    if not webbrowser.open(url):
        print("Open this URL in your browser:", url)
    try:
        redirected = getpass.getpass("Paste the full redirect URL (hidden): ").strip()
        code = callback_code(redirected, state)
        write_header(HEADER, client_id, secret, exchange(client_id, secret, code))
    except (OSError, ValueError, urllib.error.URLError):
        print("Setup failed. Check the callback, app credentials and connection, then retry.")
        return 1
    print("Created secrets.h beside the sketch. Keep the file and compiled firmware private.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
