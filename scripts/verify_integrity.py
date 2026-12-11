#!/usr/bin/env python3
"""Verify the package SHA-256 list and reject unmanifested package files."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "provenance" / "SHA256SUMS"
EXCLUDED_PARTS = {".git", ".venv", "__pycache__"}


def package_files():
    paths = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if path == MANIFEST:
            continue
        if any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        paths.append(relative.as_posix())
    return sorted(paths)


def read_manifest():
    expected = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        name = name.lstrip("* ")
        if name in expected:
            raise ValueError(f"duplicate checksum entry: {name}")
        expected[name] = digest.lower()
    return expected


def verify():
    expected = read_manifest()
    actual_files = package_files()
    missing = sorted(set(expected) - set(actual_files))
    unlisted = sorted(set(actual_files) - set(expected))
    failures = []
    for name in sorted(set(expected) & set(actual_files)):
        digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if digest != expected[name]:
            failures.append((name, expected[name], digest))
    if missing or unlisted or failures:
        if missing:
            print("Missing files:", ", ".join(missing))
        if unlisted:
            print("Unmanifested files:", ", ".join(unlisted))
        for name, expected_hash, actual_hash in failures:
            print(f"Checksum mismatch: {name} expected={expected_hash} actual={actual_hash}")
        raise SystemExit(1)
    print(f"PASS: SHA-256 verified for {len(expected)} package files.")


if __name__ == "__main__":
    verify()
