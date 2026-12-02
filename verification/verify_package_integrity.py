#!/usr/bin/env python3
"""Verifies SHA-256 checksums for every file listed in SHA256SUMS.txt."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    manifest = ROOT / "SHA256SUMS.txt"
    lines = [l.strip() for l in manifest.read_text(encoding="utf-8").splitlines() if l.strip()]
    verified = 0
    for line in lines:
        expected, rel = line.split("  ", 1)
        target = ROOT / rel
        if not target.exists():
            raise FileNotFoundError(f"Missing file: {rel}")
        got = sha256_file(target)
        if got != expected:
            raise AssertionError(f"SHA-256 mismatch for {rel}: got {got}, expected {expected}")
        verified += 1
    print(f"[OK] Verified {verified}/{len(lines)} files in SHA256SUMS.txt (100% MATCH).")


if __name__ == "__main__":
    main()
