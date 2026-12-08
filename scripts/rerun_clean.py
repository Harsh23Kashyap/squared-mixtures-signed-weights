"""Clean rerun of the sealed extension runner into results/rerun/extension.

Uses the existing locked venv (no new environment build), with bytecode writing off,
user site off, and cache directories pointed at an empty temporary folder. Keeps one
gzip receipt of the call.
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "toolkit"))
from prt import integrity  # noqa: E402

OUT = ROOT / "results" / "rerun" / "extension"
if OUT.exists():
    sys.exit(f"{OUT} exists; results are never overwritten")
OUT.parent.mkdir(parents=True, exist_ok=True)

scratch = tempfile.mkdtemp(prefix="s247-rerun-cache-")
for key, val in {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1", "PYTHONPYCACHEPREFIX": scratch,
                 "XDG_CACHE_HOME": scratch, "TORCH_HOME": scratch, "UV_NO_CACHE": "1"}.items():
    os.environ[key] = val

code = ("import sys; sys.path.insert(0, %r); import run_extension; run_extension.main(%r)"
        % (str(ROOT / "scripts"), str(OUT)))
cmd = [str(ROOT / "environment" / ".venv" / "bin" / "python"), "-B", "-c", code]
inputs = [str(ROOT / p) for p in ("PROTOCOL.md", "scripts/run_extension.py", "src/smm2d.py", "environment/uv.lock")]
receipt = integrity.run_with_receipt(cmd, str(ROOT / "results" / "receipts" / "rerun.json.gz"), cwd=str(ROOT), timeout=7200, inputs=inputs)
print(f"returncode {receipt['returncode']} timed_out {receipt['timed_out']} seconds {receipt['seconds']}")
sys.exit(receipt["returncode"] if receipt["returncode"] is not None else 124)
