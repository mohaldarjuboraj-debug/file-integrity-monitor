import hashlib
import json
import sys
from pathlib import Path

BASELINE = Path("baseline.json")
SKIP = {".git", "__pycache__"}


def hash_file(path):
    """Return the SHA-256 hash of a file."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(4096):  # read in small pieces to save memory
            digest.update(chunk)
    return digest.hexdigest()


def scan(folder):
    """Return {relative file path: hash} for every file in the folder."""
    results = {}
    for path in Path(folder).rglob("*"):
        name = path.relative_to(folder)
        if path.is_file() and not SKIP.intersection(name.parts) and path.resolve() != BASELINE.resolve():
            results[name.as_posix()] = hash_file(path)
    return results


def compare(old, new):
    """Work out which files were added, changed or deleted."""
    added = sorted(new.keys() - old.keys())
    deleted = sorted(old.keys() - new.keys())
    changed = sorted(name for name in old.keys() & new.keys() if old[name] != new[name])
    return added, changed, deleted


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("init", "check"):
        sys.exit("Usage: python3 monitor.py init|check <folder>")
    command, folder = sys.argv[1], sys.argv[2]
    if not Path(folder).is_dir():
        sys.exit(f"Not a folder: {folder}")

    if command == "init":
        files = scan(folder)
        BASELINE.write_text(json.dumps(files, indent=2))
        print(f"Baseline saved for {len(files)} files.")
        return

    if not BASELINE.exists():
        sys.exit("No baseline found. Run init first.")
    added, changed, deleted = compare(json.loads(BASELINE.read_text()), scan(folder))
    for label, names in (("ADDED", added), ("CHANGED", changed), ("DELETED", deleted)):
        for name in names:
            print(f"{label}: {name}")
    if not (added or changed or deleted):
        print("No changes detected.")


if __name__ == "__main__":
    main()