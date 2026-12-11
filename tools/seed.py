"""Fetch and verify the SoA Workbench seed data described in data/seed/manifest.json.

  python tools/seed.py fetch   # download missing (uncommitted) files, verify SHA-256
  python tools/seed.py verify  # verify every file in the manifest is present and intact

Standard library only, so it runs before any project environment exists.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

SEED_DIR = Path(__file__).resolve().parent.parent / "data" / "seed"
MANIFEST = SEED_DIR / "manifest.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    """Download with urllib; if TLS verification fails (e.g. a TLS-intercepting
    corporate proxy whose CA Python rejects), retry with the system curl, which
    uses the OS trust store. Certificate checks are never disabled."""
    try:
        with urllib.request.urlopen(url, timeout=60) as r, dest.open("wb") as out:
            out.write(r.read())
    except urllib.error.URLError as exc:
        if not isinstance(exc.reason, ssl.SSLError) or not shutil.which("curl"):
            raise
        print("         python TLS failed, retrying with system curl")
        subprocess.run(["curl", "-sSfL", "--max-time", "120", "-o", str(dest), url], check=True)


def entries(manifest: dict):
    for study in manifest["studies"]:
        for kind in ("usdm", "pdf"):
            if study.get(kind):
                yield study["key"], kind, study[kind]


def fetch(manifest: dict) -> int:
    base = manifest["source"]["base_url"]
    for key, kind, e in entries(manifest):
        target = SEED_DIR / e["path"]
        if target.exists() and sha256(target) == e["sha256"]:
            print(f"ok       {key} {kind}")
            continue
        if e["committed"]:
            print(f"MISSING  {key} {kind}: committed file absent or changed; restore it with git", file=sys.stderr)
            return 1
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".part")
        url = f"{base}/{e['remote']}"
        print(f"fetch    {key} {kind} <- {url}")
        download(url, tmp)
        got = sha256(tmp)
        if got != e["sha256"]:
            tmp.unlink()
            print(f"BAD HASH {key} {kind}: expected {e['sha256']}, got {got}", file=sys.stderr)
            return 1
        tmp.replace(target)
    return 0


def verify(manifest: dict) -> int:
    bad = 0
    for key, kind, e in entries(manifest):
        target = SEED_DIR / e["path"]
        if not target.exists():
            print(f"MISSING  {key} {kind} ({e['path']}){'' if e['committed'] else ' - run make seed-fetch'}")
            bad += 1
        elif sha256(target) != e["sha256"]:
            print(f"BAD HASH {key} {kind} ({e['path']})")
            bad += 1
        else:
            print(f"ok       {key} {kind}")
    return 1 if bad else 0


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("fetch", "verify"):
        print(__doc__)
        return 2
    manifest = json.loads(MANIFEST.read_text())
    return fetch(manifest) if cmd == "fetch" else verify(manifest)


if __name__ == "__main__":
    sys.exit(main())
