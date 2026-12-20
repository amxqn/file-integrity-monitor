"""File Integrity Monitor (FIM) — SHA-256 Baseline & Drift Detector.

Zero external dependencies — uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_baseline(directory: Path) -> dict[str, str]:
    baseline: dict[str, str] = {}
    for file_path in sorted(directory.rglob("*")):
        if file_path.is_file():
            rel = file_path.relative_to(directory).as_posix()
            baseline[rel] = sha256_file(file_path)
    return baseline


def check_integrity(directory: Path, baseline: dict[str, str]) -> dict[str, list[str]]:
    current = build_baseline(directory)
    added = sorted(set(current) - set(baseline))
    deleted = sorted(set(baseline) - set(current))
    modified = sorted(
        path for path in set(current) & set(baseline) if current[path] != baseline[path]
    )
    return {"added": added, "modified": modified, "deleted": deleted}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a SHA-256 baseline and detect added, modified, or deleted files."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a SHA-256 baseline JSON file.")
    p_init.add_argument("directory", type=Path, help="Directory to baseline.")
    p_init.add_argument("-o", "--output", type=Path, default=Path("baseline.json"))

    p_check = sub.add_parser("check", help="Compare a directory against a saved baseline.")
    p_check.add_argument("directory", type=Path, help="Directory to verify.")
    p_check.add_argument("-b", "--baseline", type=Path, default=Path("baseline.json"))

    args = parser.parse_args()

    if args.command == "init":
        baseline = build_baseline(args.directory)
        args.output.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
        print(f"Baseline created with {len(baseline)} file(s) -> {args.output}")
    elif args.command == "check":
        baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
        diff = check_integrity(args.directory, baseline)
        total = sum(len(v) for v in diff.values())
        if total == 0:
            print("OK: No file integrity violations detected.")
        else:
            print(f"ALERT: {total} change(s) detected!")
            for key in ("added", "modified", "deleted"):
                for item in diff[key]:
                    print(f"  [{key.upper()}] {item}")


if __name__ == "__main__":
    main()
