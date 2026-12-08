"""Runs the sealed extension runner once and keeps a gzip receipt of that call."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "toolkit"))
from prt import integrity  # noqa: E402

cmd = [str(ROOT / "environment" / ".venv" / "bin" / "python"), str(ROOT / "scripts" / "run_extension.py")]
inputs = [str(ROOT / p) for p in ("PROTOCOL.md", "scripts/run_extension.py", "src/smm2d.py", "environment/uv.lock")]
receipt = integrity.run_with_receipt(cmd, str(ROOT / "results" / "receipts" / "extension.json.gz"), cwd=str(ROOT), timeout=7200, inputs=inputs)
print(f"returncode {receipt['returncode']} timed_out {receipt['timed_out']} seconds {receipt['seconds']}")
sys.exit(receipt["returncode"] if receipt["returncode"] is not None else 124)
