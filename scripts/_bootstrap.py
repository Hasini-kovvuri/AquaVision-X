"""Put the repo root on sys.path so scripts can import ``models`` and ``training``.

Usage at the top of a script in scripts/:  ``import _bootstrap  # noqa: F401``
Status: written, not executed (RISK-006).
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
