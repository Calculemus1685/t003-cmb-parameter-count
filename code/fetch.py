#!/usr/bin/env python3
"""Retrieve a public data product and log its provenance.

One entry per file in data/download_log.json: the URL actually requested, the URL
after redirects, the retrieval timestamp in UTC, the byte count as it landed on
disk, the SHA-256 of that file, and a note saying what the file is for.

The byte count is taken from the file on disk, never from the Content-Length
header: the Planck Legacy Archive serves these products chunked and sends no
Content-Length at all, so a header-derived size would be a number nobody checked.

That leaves nothing in the response to check completeness against, and the PLA
does truncate: in Phase 4 it closed the connection mid-stream on five of thirteen
products (curl exit 18). A short file is not an error the server reports, and the
first version of this script hashed one and logged it as a success. Pass the size
from the product catalogue as <expect-bytes> and the file is checked before it is
logged; a mismatch removes the file and raises.

Resuming is deliberately not attempted. The PLA ignores HTTP Range: a request with
`Range: bytes=100-199` is answered 200 with the entire body, not 206 with 100 bytes.
`curl -C -` against it would therefore append a whole second copy to a partial file
and produce a corrupt archive larger than the real one, which no size check that
tests only for shortness would catch. Every attempt starts from an empty file.

Usage:
    fetch.py <url> <dest-relative-to-data> <note> [<expect-bytes>]
"""
import fcntl
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
DATA = PROJ / "data"
LOG = DATA / "download_log.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def load_log() -> list:
    if LOG.exists():
        return json.loads(LOG.read_text())
    return []


def save_log(entries: list) -> None:
    LOG.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n")


ATTEMPTS = 4


def fetch(url: str, dest_rel: str, note: str, expect_bytes: int | None = None) -> dict:
    dest = DATA / dest_rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    # -L follow redirects, -f fail on HTTP error. No -C -: see the module docstring.
    cmd = ["curl", "-fL", "--retry", "5", "--retry-delay", "10",
           "-w", "%{url_effective}\\n%{http_code}\\n", "-o", str(dest), url]
    last = ""
    for attempt in range(1, ATTEMPTS + 1):
        dest.unlink(missing_ok=True)
        proc = subprocess.run(cmd, capture_output=True, text=True)
        got = dest.stat().st_size if dest.exists() else 0
        if proc.returncode != 0:
            last = f"curl exit {proc.returncode} after {got} B"
        elif expect_bytes is not None and got != expect_bytes:
            last = f"got {got} B, catalogue says {expect_bytes} B"
        else:
            break
        print(f"  attempt {attempt}/{ATTEMPTS} failed: {last}", file=sys.stderr)
        if attempt < ATTEMPTS:
            time.sleep(20)
    else:
        dest.unlink(missing_ok=True)
        raise SystemExit(f"{ATTEMPTS} attempts failed for {url}: {last}\n{proc.stderr}")
    eff_url, http_code = proc.stdout.strip().splitlines()[-2:]
    entry = {
        "file": str(dest.relative_to(PROJ)),
        "url_requested": url,
        "url_effective": eff_url,
        "http_status": http_code,
        "retrieved_utc_start": started,
        "retrieved_utc_end": datetime.now(timezone.utc).isoformat(),
        "bytes": dest.stat().st_size,
        "bytes_expected": expect_bytes,
        "sha256": sha256(dest),
        "note": note,
    }
    # Phase 4 runs two download streams at once (Planck Legacy Archive and NASA
    # LAMBDA), and the log is a whole-file read-modify-write. Without a lock the
    # slower writer silently drops the faster one's entries.
    with (DATA / ".download_log.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        entries = [e for e in load_log() if e["file"] != entry["file"]]
        entries.append(entry)
        save_log(entries)
    return entry


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    expect = int(sys.argv[4]) if len(sys.argv) == 5 else None
    e = fetch(sys.argv[1], sys.argv[2], sys.argv[3], expect)
    print(json.dumps(e, indent=2))
