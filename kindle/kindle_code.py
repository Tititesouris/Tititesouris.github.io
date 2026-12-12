import os
import ssl
import time
import urllib.request

URL = "https://tititesouris.github.io/kindle/kindle_display.png"
TMP_IMG = "/tmp/screen.png"

# Ignore SSL date errors in case the Kindle's clock resets to 1970
ctx = ssl._create_unverified_context()

# Stop Kindle UI and sleep daemon
os.system("/etc/init.d/framework stop")
os.system("/etc/init.d/powerd stop")

while True:
    try:
        # Append timestamp to bypass GitHub Pages CDN cache
        req_url = f"{URL}?t={int(time.time())}"
        with urllib.request.urlopen(req_url, context=ctx, timeout=15) as resp:
            with open(TMP_IMG, "wb") as f:
                f.write(resp.read())

        os.system("eips -c")
        os.system(f"eips -g {TMP_IMG}")
    except Exception as e:
        print("Fetch error:", e)

    time.sleep(60)
EOF