"""Primary endpoint R and secondary measures from results/extension/results.json, as PROTOCOL.md defines them."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "toolkit"))
from prt import integrity  # noqa: E402

MODELS = ("MPC", "MPC2", "NPC2", "NPC2w")


def ratio(ll):
    gap = ll["NPC2"].mean() - ll["MPC2"].mean()
    return (ll["NPC2w"].mean() - ll["MPC2"].mean()) / gap, gap


def paired_interval(d, rng, n_boot):
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    m = d[idx].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def main(run_dir=ROOT / "results" / "extension"):
    runs = json.loads((Path(run_dir) / "results.json").read_text())["runs"]
    by_seed = {}
    for r in runs:
        by_seed.setdefault(r["data_seed"], {})[r["model"]] = r
    complete = sorted(s for s, m in by_seed.items() if all(k in m and np.isfinite(m[k]["test_ll"]) for k in MODELS))
    ll = {k: np.array([by_seed[s][k]["test_ll"] for s in complete]) for k in MODELS}
    r_point, gap = ratio(ll)
    rng = np.random.default_rng(0)
    n_boot = 10_000
    idx = rng.integers(0, len(complete), size=(n_boot, len(complete)))
    boots = []
    for row in idx:
        boots.append(ratio({k: v[row] for k, v in ll.items()})[0])
    boots = np.array(boots)
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    d_w_m2 = ll["NPC2w"] - ll["MPC2"]
    d_n_w = ll["NPC2"] - ll["NPC2w"]
    neg = [by_seed[s]["NPC2w"]["n_negative_weights"] for s in complete]
    ci_rng = np.random.default_rng(0)
    ci_wm = paired_interval(d_w_m2, ci_rng, n_boot)
    ci_nw = paired_interval(d_n_w, ci_rng, n_boot)
    out = {
        "label": "actual local execution",
        "source": "results/extension/results.json",
        "draws_complete": len(complete),
        "draws_total": len(by_seed),
        "primary": {
            "R": float(r_point), "R_ci95": [lo, hi], "bootstrap": {"resamples": n_boot, "numpy_seed": 0},
            "gap_NPC2_minus_MPC2": float(gap),
            "target_R_below_0.5_and_upper_below_0.8": bool(r_point < 0.5 and hi < 0.8),
            "inconclusive": bool((lo <= 0.2 and hi >= 0.8) or gap < 0.1 or len(by_seed) - len(complete) > 2),
        },
        "mean_test_ll": {k: float(v.mean()) for k, v in ll.items()},
        "sd_test_ll": {k: float(v.std(ddof=1)) for k, v in ll.items()},
        "NPC2w_minus_MPC2": {"mean": float(d_w_m2.mean()), "ci95": ci_wm, "positive_draws": int((d_w_m2 > 0).sum())},
        "NPC2_minus_NPC2w": {"mean": float(d_n_w.mean()), "ci95": ci_nw, "positive_draws": int((d_n_w > 0).sum())},
        "NPC2w_negative_weights_per_draw": neg,
        "NPC2w_draws_with_zero_negative_weights": int(sum(n == 0 for n in neg)),
        "paper_ordering_draws": int(sum(by_seed[s]["NPC2"]["test_ll"] > by_seed[s]["MPC2"]["test_ll"] > by_seed[s]["MPC"]["test_ll"] for s in complete)),
        "runs_at_400_epoch_cap": int(sum(r["epochs"] >= 400 for r in runs)),
        "seconds_total": round(sum(r["seconds"] for r in runs), 2),
        "seconds_per_run_mean": round(sum(r["seconds"] for r in runs) / len(runs), 2),
    }
    with integrity.open_new(Path(run_dir) / "summary.json") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
