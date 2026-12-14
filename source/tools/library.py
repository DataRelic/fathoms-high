"""Fetch the exact public-domain performances used in the score. No network at render time."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
import hashlib
import json
import time

import requests


ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "assets/music"
VERSIONS = {
    "VSCO-2-CE": "440300901dfe9275fd84e0b7763af1f8443ae62e",
    "VCSL": "c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e",
}


def include(lib, path):
    if path in ("LICENSE", "README.md"):
        return True
    if not path.lower().endswith(".wav"):
        return False
    if lib == "VSCO-2-CE":
        return path.startswith((
            "Strings/", "Woodwinds/", "Brass/F Horn/", "Brass/Tuba/",
            "Brass/Tenor Trombone/", "Brass/Trumpet/sus", "Brass/Trumpet/stac",
            "Keys/Upright Nr1/", "Percussion/Timpani/", "Percussion/Glock/",
            "Percussion/Marimba/", "Percussion/BDrum", "Percussion/Claves",
            "Percussion/LogDrum", "Percussion/BellTree", "Percussion/Ratchet",
            "Percussion/Snare", "Percussion/Triangle", "VSCO 1 Percussion/varMetal/Cymbals/",
        ))
    return any("/" + x + "/" in path for x in (
        "Ocarina, Typical/Sustains", "Train Whistle, Toy", "Wine Glasses/Sustains",
        "Hand Chimes", "Ocean Drum", "Frame Drum", "Tambourine 1", "Shaker, Small",
        "Suspended Cymbal 1", "Woodblock", "Glockenspiel", "Bell Tree", "Clash Cymbals 1",
        "Harmonica-Hohner-Special20-C", "Tubular Bells 1",
    ))


def manifest():
    index = BANK / "manifest.json"
    if index.exists():
        return json.loads(index.read_text())
    files = []
    for lib, commit in VERSIONS.items():
        url = f"https://api.github.com/repos/sgossner/{lib}/git/trees/{commit}?recursive=1"
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        data = r.json()
        assert data["sha"] == commit and not data["truncated"]
        for f in data["tree"]:
            if f["type"] == "blob" and include(lib, f["path"]):
                files.append([lib, f["path"], f["size"], f["sha"]])
    index.write_text(json.dumps(files, indent=1))
    return files


def fetch(row):
    lib, name, size, digest = row
    dest = BANK / lib / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://raw.githubusercontent.com/sgossner/{lib}/{VERSIONS[lib]}/{quote(name)}"
    header = f"blob {size}\0".encode()
    if dest.is_file() and hashlib.sha1(header + dest.read_bytes()).hexdigest() == digest:
        return
    for retry in range(6):
        try:
            r = requests.get(url, timeout=50)
            r.raise_for_status()
            payload = r.content
            if hashlib.sha1(header + payload).hexdigest() != digest:
                raise ValueError(f"Bad data for {name}")
            dest.write_bytes(payload)
            return
        except (ValueError, requests.RequestException):
            if retry == 5:
                raise
            time.sleep(2**retry)


if __name__ == "__main__":
    BANK.mkdir(exist_ok=True, parents=True)
    rows = manifest()
    print(f"Checking {len(rows)} files ({sum(x[2] for x in rows)/1e9:.2f} GB)", flush=True)
    with ThreadPoolExecutor(6) as pool:
        for i, _ in enumerate(pool.map(fetch, rows), 1):
            if i % 100 == 0:
                print(i, flush=True)
    print("All library files verified.")
