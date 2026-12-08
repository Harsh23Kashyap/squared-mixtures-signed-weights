"""Development-slice baseline: rings, K=4, data seed 42, model seeds 0-2, MPC / MPC2 / NPC2."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parents[1] / "toolkit"))
import smm2d  # noqa: E402
from prt import integrity  # noqa: E402

out_dir = ROOT / "results" / "baseline-dev"
progress = out_dir / "progress.jsonl"
rows = []
for seed in (0, 1, 2):
    for kind in ("MPC", "MPC2", "NPC2"):
        t0 = time.time()
        r = smm2d.train(kind, 4, "rings", 42, seed)
        r["seconds"] = round(time.time() - t0, 2)
        rows.append(r)
        out_dir.mkdir(parents=True, exist_ok=True)
        integrity.append_progress(progress, r)
        print(json.dumps(r), flush=True)
with integrity.open_new(out_dir / "results.json", "x") as f:
    json.dump({"label": "actual local execution", "slice": "development", "runs": rows}, f, indent=1)
