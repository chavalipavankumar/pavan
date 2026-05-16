"""List models available to your Groq API key (reads GROQ_API_KEY from environment or .env)."""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Project root: .../AnalyticsGPT/scripts -> parent
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass

URL = "https://api.groq.com/openai/v1/models"

# Groq sits behind Cloudflare; the default Python urllib User-Agent often gets HTTP 403
# with body "error code: 1010". A normal browser UA avoids that block.
_HEADERS_BASE = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def main():
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        print("Set GROQ_API_KEY in your environment or in .env at the project root.", file=sys.stderr)
        sys.exit(1)
    headers = {**_HEADERS_BASE, "Authorization": f"Bearer {key}"}
    req = urllib.request.Request(URL, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(e.read().decode() or str(e), file=sys.stderr)
        sys.exit(e.code)
    models = data.get("data") or data
    if isinstance(models, list):
        for m in sorted(models, key=lambda x: x.get("id", "")):
            mid = m.get("id", m)
            print(mid if isinstance(mid, str) else json.dumps(m))
    else:
        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
