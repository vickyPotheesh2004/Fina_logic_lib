from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)


def main() -> int:
    if not (ROOT / "pyproject.toml").exists():
        print("pyproject.toml not found in project root.", file=sys.stderr)
        return 1

    if DIST.exists():
        shutil.rmtree(DIST)

    run([sys.executable, "-m", "pytest", "tests/", "-v"])
    run([sys.executable, "-m", "build"])
    dist_files = sorted(str(p) for p in DIST.glob("*"))
    if not dist_files:
        print("No build artifacts found in dist/.", file=sys.stderr)
        return 1
    run([sys.executable, "-m", "twine", "check", *dist_files])
    print("Release checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
