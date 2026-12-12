import hashlib
import os
import ssl
import time
import urllib.request
from PIL import Image

BASE_URL = "https://tititesouris.github.io/kindle"
IMG_URL = f"{BASE_URL}/kindle_display.png"
CFG_URL = f"{BASE_URL}/kindle_config.json"
RAW_IMG = "/tmp/raw_screen.png"
FINAL_IMG = "/tmp/screen.png"

# 1min: 60 (only in debug mode, consumes too much battery otherwise)
# 15min: 900, 20min: 1200, 30min: 1800, 1h: 3600
REFRESH_SECONDS = 60

ctx = ssl._create_unverified_context()

# Stop Amazon's UI and sleep daemon
os.system("/etc/init.d/framework stop")
os.system("/etc/init.d/powerd stop")

last_hash = None
draw_count = 0

def fetch_config():
    try:
        req_url = f"{CFG_URL}?t={int(time.time())}"
        with urllib.request.urlopen(req_url, context=ctx, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print("Config fetch error:", e)
        return {}


while True:
    cfg = fetch_config()
    debug_mode = cfg.get("debug_mode", True)

    if not debug_mode:
        # Turn Wi-Fi on and wait up to 60s for an IP address
        os.system("lipc-set-prop com.lab126.wifid enable 1")
        for _ in range(60):
            if os.popen("ifconfig wlan0 | grep 'inet addr'").read().strip():
                break
            time.sleep(1)

    try:
        # Append timestamp to bypass CDN caching
        req_url = f"{IMG_URL}?t={int(time.time())}"
        with urllib.request.urlopen(req_url, context=ctx, timeout=15) as resp:
            data = resp.read()

        # Only redraw the E-Ink screen if the image actually changed
        current_hash = hashlib.md5(data).hexdigest()
        if current_hash != last_hash:
            with open(RAW_IMG, "wb") as f:
                f.write(data)

            # Guarantee 600x800 8-bit grayscale format for eips
            with Image.open(RAW_IMG) as img:
                # Uncomment next line if the server outputs 800x600 landscape:
                # img = img.rotate(90, expand=True)
                img = img.resize((600, 800))
                img = img.convert("L")
                img.save(FINAL_IMG)

            # Full black-to-white flash every 10 updates to clear E-Ink ghosting
            if draw_count % 10 == 0:
                os.system("eips -c")
            os.system(f"eips -g {FINAL_IMG}")

            last_hash = current_hash
            draw_count += 1
    except Exception as e:
        print("Error:", e)

    if debug_mode:
        time.sleep(REFRESH_SECONDS)
    else:
        # Turn Wi-Fi off and put hardware into deep sleep
        os.system("lipc-set-prop com.lab126.wifid enable 0")
        time.sleep(2)
        os.system(f"rtcwake -m mem -s {REFRESH_SECONDS}")