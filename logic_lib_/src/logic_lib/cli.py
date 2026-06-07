from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _run(module: str) -> int:
    root = _project_root()
    cmd = [sys.executable, "-m", module]
    proc = subprocess.run(cmd, cwd=root)
    return proc.returncode


def release_check() -> int:
    return _run("scripts.check_release")


def publish() -> int:
    return _run("scripts.publish")
