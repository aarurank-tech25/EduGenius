import sys
from pathlib import Path

# Ensure repository root is on sys.path so `ml` package is importable
# regardless of whether uvicorn is launched from `backend/` or repo root.
_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
