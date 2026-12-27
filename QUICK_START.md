# Quick Flash Reference Card

## Files You'll Need


- `spotify_viz_wifi.ino` — Main sketch
- `settings.h` — WiFi settings interface
- `control_panel.h` — Track control UI
- `spotify_certs.h` — HTTPS certificate validation
- `get_spotify_token.py` — Generate Spotify token (run once on PC)
- `FLASHING.md` — Detailed setup guide

## 3-Minute Quick Start

### 1. Get Spotify Token

Register `http://127.0.0.1:8888/callback` exactly in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard). See [Spotify redirect rules](https://developer.spotify.com/documentation/web-api/concepts/redirect_uri).

From a terminal in the sketch folder, run `python get_spotify_token.py` with Python 3.10 or newer. Enter the client ID and secret when prompted. Authorize in the browser and paste the full redirect URL back into the hidden prompt. A blank or unreachable callback page is expected.

The helper creates `secrets.h` next to the sketch. Git ignores this file. To regenerate it, first move the existing file outside the project. Keep that copy private. Never post the redirect URL, the header or a configured firmware binary.

### 2. Configure Wi-Fi

Use the device settings screen for Wi-Fi or append these optional defaults to your local `secrets.h` file.

```cpp
#define DEFAULT_SSID "YourNetworkName"
#define DEFAULT_PASS "YourPassword"
```

### 3. Configure TFT_eSPI
Path: `Documents/Arduino/libraries/TFT_eSPI/User_Setup.h`

Key settings:
```cpp
#define ILI9341_DRIVER
#define TFT_MOSI  13
#define TFT_SCLK  14
#define TFT_CS    15
#define TFT_DC     2
#define TFT_BL    21
#define TOUCH_CS  33
#define SPI_FREQUENCY 55000000
```

### 4. Arduino IDE Settings
- Board: **ESP32 Dev Module**
- Partition: **Default 4MB with spiffs**
- CPU: **240 MHz**
- Speed: **921600**

### 5. Upload to CYD
- Connect via USB-C
- Click Upload
- (If stuck: hold BOOT while connecting, then upload)

### 7. Done! 🎉
- WiFi auto-connects
- Spotify syncs within 3 seconds of playback
- Tap screen to cycle visualizations
- Tap menu button (bottom-left) for control panel

---

## Status Indicators (HUD Top-Right)

| Indicator | Meaning |
|-----------|---------|
| 🟢 Green + bars | WiFi connected, playing music |
| 🟡 Yellow + bars | WiFi connected, no track playing |
| 🔴 Red dot | API error or connection lost |
| ❌ Red "!" | No WiFi connection |

---

## Default Button Actions

| Control | Action |
|---------|--------|
| **Tap anywhere** | Cycle visualization mode |
| **Menu button** (☰ bottom-left) | Open Control Panel |
| **Gear icon** (⚙ bottom-right) | WiFi settings |
| **BOOT button** | Cycle mode |

---

## If Something Goes Wrong

**Display shows garbage?**
→ Fix TFT_eSPI User_Setup.h, make sure all pins match

**Won't flash?**
→ Hold BOOT button while connecting USB, then upload

**No Spotify sync?**
→ Check REFRESH_TOKEN is correct, start Spotify playback first

**WiFi won't connect?**
→ Use gear icon to enter SSID/password via on-screen keyboard

**See red error LED?**
→ Open Control Panel → Spotify Account → Reconnect

---

## Full Setup Guide

See **FLASHING.md** in repo for complete troubleshooting & detailed steps.
