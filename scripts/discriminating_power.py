"""Paired-gap precision on the development slice; picks the smallest cohort that clears the precision floor."""
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "toolkit"))
from prt import integrity  # noqa: E402

FLOOR = 0.05
runs = json.load(open(ROOT / "results/baseline-dev/results.json"))["runs"]
ll = {(r["model"], r["model_seed"]): r["test_ll"] for r in runs}
seeds = sorted({r["model_seed"] for r in runs})
gaps = {name: [ll[(a, s)] - ll[(b, s)] for s in seeds] for name, a, b in
        [("NPC2-MPC", "NPC2", "MPC"), ("NPC2-MPC2", "NPC2", "MPC2"), ("MPC2-MPC", "MPC2", "MPC")]}
summary = {k: {"per_seed": v, "mean": statistics.mean(v), "sd": statistics.stdev(v)} for k, v in gaps.items()}
sd = max(s["sd"] for s in summary.values())
n_needed = math.ceil((1.96 * sd / FLOOR) ** 2)
out = {"label": "actual local execution", "slice": "development (rings, data seed 42, model seeds 0-2, K=4)",
       "gaps": summary, "sd_used": sd, "precision_floor_nats": FLOOR,
       "rule": "n >= (1.96 * sd / floor)^2 for a 95% CI half-width at or under the floor",
       "n_needed": n_needed, "ordering_resolved": all(min(s["per_seed"]) > 0 for s in summary.values())}
with integrity.open_new(ROOT / "results/discriminating-power.json") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
