from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)


def main() -> int:
    token = os.getenv("TWINE_PASSWORD")
    if not token:
        print("TWINE_PASSWORD is not set. Export your PyPI token first.", file=sys.stderr)
        return 1

    artifacts = sorted(str(p) for p in DIST.glob("*"))
    if not artifacts:
        print("No dist artifacts found. Run scripts/check_release.py first.", file=sys.stderr)
        return 1

    run([sys.executable, "-m", "twine", "upload", *artifacts])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
