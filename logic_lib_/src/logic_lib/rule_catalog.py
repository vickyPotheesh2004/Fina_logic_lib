from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[2]
REGISTRY_FILE = ROOT / "rule_registry.py"

_spec = importlib.util.spec_from_file_location("_pdr_rule_registry", REGISTRY_FILE)
if _spec is None or _spec.loader is None:
    raise RuntimeError(f"Unable to load rule registry from {REGISTRY_FILE}")
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)

LAYERS: Dict[str, Dict[str, Any]] = _module.LAYERS
