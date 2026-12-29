"""Small helper for the Census Bureau PUMS API. The key is read at run time from a file (default ~/.config/census/key) and is
never printed, logged or written: every message is masked."""
import json, os, subprocess, sys, urllib.parse

BASE = "https://api.census.gov/data/2017/acs/acs5/pums"


def read_key(path=None):
    path = os.path.expanduser(path or os.environ.get("CENSUS_KEY_FILE", "~/.config/census/key"))
    if not os.path.exists(path):
        sys.exit(f"STOP: no Census API key file at {path}")
    return open(path).read().strip()


def mask(text, key):
    return text.replace(key, "KEY") if key else text


def request_text(params):
    """The request as kept in files: the key is written as key=KEY."""
    return BASE + "?" + "&".join(params) + "&key=KEY"


def get(params, key, max_bytes=60_000_000):
    url = BASE + "?" + "&".join(params) + "&key=" + urllib.parse.quote(key)
    # curl with its own default identity; no redirect following (a redirect means a refused request)
    p = subprocess.run(["curl", "-s", "--max-time", "300", "--max-filesize", str(max_bytes), "-w", "\n%{http_code}", url],
                       capture_output=True, text=True)
    body, _, code = p.stdout.rpartition("\n")
    if code != "200":
        sys.exit(mask(f"STOP: API answered {code} for {request_text(params)}: {body[:300]}", key))
    try:
        return json.loads(body), len(body)
    except json.JSONDecodeError:
        sys.exit(mask(f"STOP: API answer is not JSON for {request_text(params)}: {body[:300]}", key))
