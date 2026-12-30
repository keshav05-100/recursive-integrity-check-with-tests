#!/usr/bin/env python3
"""File integrity monitor for test_folder.

    python3 hash_monitor.py            print current hashes
    python3 hash_monitor.py baseline   save the hashes as the trusted state
    python3 hash_monitor.py check      compare the folder with the baseline
"""
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEST_FOLDER = HERE / "test_folder"
BASELINE = HERE / "baseline.json"   # kept outside the monitored folder


def hash_file(path):
    """Return the SHA-256 hash of a file, or None if it can't be read."""
    sha = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(4096):   # read 4 KB at a time
                sha.update(chunk)
    except OSError as error:               # missing, no permission, etc.
        print(f"ERROR  {path}: {error.strerror}")
        return None
    return sha.hexdigest()


def _stop(error):
    """os.walk skips unreadable folders silently unless we raise."""
    raise error


def snapshot(folder):
    """Walk folder and subfolders. Return {relative path: hash}."""
    result = {}
    for root, _dirs, files in os.walk(folder, onerror=_stop):
        for name in files:
            path = Path(root) / name
            result[path.relative_to(folder).as_posix()] = hash_file(path)
    return result


def compare(old, new):
    """Return the differences between two snapshots."""
    common = old.keys() & new.keys()
    return {
        "added": sorted(new.keys() - old.keys()),
        "modified": sorted(p for p in common if new[p] is not None and new[p] != old[p]),
        "deleted": sorted(old.keys() - new.keys()),
        "unreadable": sorted(p for p in new if new[p] is None),
    }


def save_baseline(folder, baseline):
    """Save a snapshot. Return the exit code."""
    hashes = snapshot(folder)
    if None in hashes.values():
        print("Baseline NOT saved: fix the unreadable files first.")
        return 2
    baseline.write_text(json.dumps(hashes, indent=2, sort_keys=True))
    print(f"Baseline saved: {len(hashes)} files.")
    return 0


def check(folder, baseline):
    """Compare folder with the baseline. Return the exit code."""
    try:
        old = json.loads(baseline.read_text())
    except FileNotFoundError:
        print("No baseline yet. Run: python3 hash_monitor.py baseline")
        return 2
    except ValueError:
        print("Baseline is damaged.")
        return 2

    changes = compare(old, snapshot(folder))
    for section in ("added", "modified", "deleted"):
        print(f"\n{section.upper()} ({len(changes[section])})")
        for path in changes[section]:
            print(f"  {path}")

    if changes["unreadable"]:
        print(f"\nUNREADABLE ({len(changes['unreadable'])})")
        for path in changes["unreadable"]:
            print(f"  {path}")

    if changes["added"] or changes["modified"] or changes["deleted"]:
        return 1
    if changes["unreadable"]:
        print("\nCheck incomplete: some files could not be read.")
        return 2
    print("\nOK: no changes.")
    return 0


def main(argv):
    command = argv[0] if argv else "show"
    try:
        if command == "baseline":
            return save_baseline(TEST_FOLDER, BASELINE)
        if command == "check":
            return check(TEST_FOLDER, BASELINE)
        if command == "show":
            for path, digest in sorted(snapshot(TEST_FOLDER).items()):
                if digest:
                    print(f"{digest}  {path}")
            return 0
    except OSError as error:
        print(f"ERROR  {error.filename}: {error.strerror}")
        return 2
    print("Usage: python3 hash_monitor.py [baseline|check]")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
