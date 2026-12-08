"""Separate validator for the sealed extension run.

Reads results/extension/results.json, progress.jsonl and summary.json, recomputes the
primary endpoint and every reported count from PROTOCOL.md definitions, and checks that
planted corruptions are rejected. Uses only numpy and the standard library.

Usage: python validate/validate_extension.py [results_dir] [output_json]
"""
import copy
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

PKG = Path(__file__).resolve().parents[1]
MODELS = ("MPC", "MPC2", "NPC2", "NPC2w")
SEEDS = list(range(1000, 1012))
N_BOOT, BOOT_SEED, CAP, N_PARAMS = 10_000, 0, 400, 260
TOL = 1e-9


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def by_seed(runs):
    table = {}
    for r in runs:
        table.setdefault(r["data_seed"], {})[r["model"]] = r
    return table


def endpoint(runs):
    """R from cohort means, its percentile bootstrap interval, and the per-draw counts."""
    t = by_seed(runs)
    complete = [s for s in sorted(t) if all(m in t[s] and math.isfinite(t[s][m]["test_ll"]) for m in MODELS)]
    ll = {m: np.array([t[s][m]["test_ll"] for s in complete]) for m in MODELS}
    gap = ll["NPC2"].mean() - ll["MPC2"].mean()
    r_point = (ll["NPC2w"].mean() - ll["MPC2"].mean()) / gap
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(complete), size=(N_BOOT, len(complete)))
    m2, n2, w = ll["MPC2"][idx].mean(1), ll["NPC2"][idx].mean(1), ll["NPC2w"][idx].mean(1)
    boots = (w - m2) / (n2 - m2)
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    neg = [t[s]["NPC2w"]["n_negative_weights"] for s in complete]
    return {
        "complete": complete,
        "R": float(r_point),
        "R_ci95": [lo, hi],
        "gap": float(gap),
        "inconclusive": bool(gap < 0.1 or (lo <= 0.2 and hi >= 0.8) or len(complete) < 10),
        "target_met": bool(r_point < 0.5 and hi < 0.8),
        "mean": {m: float(ll[m].mean()) for m in MODELS},
        "sd": {m: float(ll[m].std(ddof=1)) for m in MODELS},
        "w_minus_m2_mean": float((ll["NPC2w"] - ll["MPC2"]).mean()),
        "w_minus_m2_positive": int(((ll["NPC2w"] - ll["MPC2"]) > 0).sum()),
        "n_minus_w_mean": float((ll["NPC2"] - ll["NPC2w"]).mean()),
        "n_minus_w_positive": int(((ll["NPC2"] - ll["NPC2w"]) > 0).sum()),
        "neg_weights": neg,
        "zero_neg_draws": int(sum(n == 0 for n in neg)),
        "ordering": int(sum(t[s]["NPC2"]["test_ll"] > t[s]["MPC2"]["test_ll"] > t[s]["MPC"]["test_ll"] for s in complete)),
        "cap_runs": int(sum(r["epochs"] >= CAP for r in runs)),
        "seconds_total": round(sum(r["seconds"] for r in runs), 2),
    }


def close(a, b):
    return abs(a - b) <= TOL * max(1.0, abs(b))


def run_checks(res, progress, summary):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    runs = res["runs"]
    add("data_seeds field is 1000 to 1011", list(res["data_seeds"]) == SEEDS, str(res["data_seeds"]))
    add("48 runs", len(runs) == 48, f"{len(runs)} runs")
    expected_order = [(s, m) for s in SEEDS for m in MODELS]
    add("run order is seed-major, model order MPC, MPC2, NPC2, NPC2w",
        [(r["data_seed"], r["model"]) for r in runs] == expected_order)
    add("each (seed, model) appears exactly once", len({(r["data_seed"], r["model"]) for r in runs}) == 48)
    add("model_seed equals data_seed in every run", all(r["model_seed"] == r["data_seed"] for r in runs))
    add("K = 4, rings, 260 parameters in every run",
        all(r["K"] == 4 and r["dataset"] == "rings" and r["n_params"] == N_PARAMS for r in runs))
    add("every log-likelihood finite", all(math.isfinite(r["test_ll"]) and math.isfinite(r["valid_ll"]) for r in runs))
    add("epochs between 1 and the 400 cap", all(1 <= r["epochs"] <= CAP for r in runs))
    add("non-negative weight counts are 0 for MPC and MPC2, within 0 to 4 for signed models",
        all((r["n_negative_weights"] == 0) if r["model"] in ("MPC", "MPC2") else (0 <= r["n_negative_weights"] <= 4) for r in runs))
    add("results.json rows equal progress.jsonl rows in order", runs == progress,
        f"{len(progress)} progress rows")

    e = endpoint(runs)
    p = summary["primary"]
    add("draws complete 12 of 12", len(e["complete"]) == summary["draws_complete"] == 12 and summary["draws_total"] == 12)
    add("R recomputed", close(e["R"], p["R"]), f"{e['R']:.12f} vs {p['R']:.12f}")
    add("R 95% bootstrap interval recomputed", close(e["R_ci95"][0], p["R_ci95"][0]) and close(e["R_ci95"][1], p["R_ci95"][1]),
        f"{e['R_ci95']} vs {p['R_ci95']}")
    add("bootstrap settings 10000 resamples, seed 0", p["bootstrap"] == {"resamples": N_BOOT, "numpy_seed": BOOT_SEED})
    add("NPC2 minus MPC2 gap recomputed", close(e["gap"], p["gap_NPC2_minus_MPC2"]), f"{e['gap']:.12f}")
    add("inconclusive flag follows the sealed rule", e["inconclusive"] == p["inconclusive"])
    add("target flag recomputed", e["target_met"] == p["target_R_below_0.5_and_upper_below_0.8"])
    add("mean test LL per model", all(close(e["mean"][m], summary["mean_test_ll"][m]) for m in MODELS))
    add("SD test LL per model (ddof 1)", all(close(e["sd"][m], summary["sd_test_ll"][m]) for m in MODELS))
    add("identity R x gap = mean(NPC2w) minus mean(MPC2)",
        close(e["R"] * e["gap"], e["mean"]["NPC2w"] - e["mean"]["MPC2"]))
    add("identity paired mean NPC2w minus MPC2 equals difference of means",
        close(e["w_minus_m2_mean"], e["mean"]["NPC2w"] - e["mean"]["MPC2"]))
    add("NPC2w minus MPC2 mean and positive draws",
        close(e["w_minus_m2_mean"], summary["NPC2w_minus_MPC2"]["mean"]) and e["w_minus_m2_positive"] == summary["NPC2w_minus_MPC2"]["positive_draws"],
        f"positive {e['w_minus_m2_positive']} of 12")
    add("NPC2 minus NPC2w mean and positive draws",
        close(e["n_minus_w_mean"], summary["NPC2_minus_NPC2w"]["mean"]) and e["n_minus_w_positive"] == summary["NPC2_minus_NPC2w"]["positive_draws"],
        f"positive {e['n_minus_w_positive']} of 12")
    add("NPC2w negative weights per draw", e["neg_weights"] == summary["NPC2w_negative_weights_per_draw"], str(e["neg_weights"]))
    add("NPC2w draws with zero negative weights", e["zero_neg_draws"] == summary["NPC2w_draws_with_zero_negative_weights"],
        f"{e['zero_neg_draws']} of 12; collapse rule needs more than 6")
    add("paper ordering draws", e["ordering"] == summary["paper_ordering_draws"], f"{e['ordering']} of 12")
    add("runs at 400-epoch cap", e["cap_runs"] == summary["runs_at_400_epoch_cap"], f"{e['cap_runs']} of 48")
    add("seconds total", abs(e["seconds_total"] - summary["seconds_total"]) < 0.011, f"{e['seconds_total']}")
    return checks, e


def corruptions(res):
    def reorder(d):
        d["runs"][0], d["runs"][5] = d["runs"][5], d["runs"][0]

    def score_change(d):
        d["runs"][7]["test_ll"] += 0.01

    def membership_change(d):
        d["runs"][9]["data_seed"] = 1012
        d["runs"][9]["model_seed"] = 1012

    def label_flip(d):
        d["runs"][1]["model"], d["runs"][3]["model"] = "NPC2w", "MPC2"

    def drop_run(d):
        d["runs"].pop(20)

    for name, fn in (("reorder two runs", reorder), ("change one test score by 0.01 nats", score_change),
                     ("move one run to an unseen seed", membership_change), ("flip MPC2 and NPC2w labels in one draw", label_flip),
                     ("drop one run", drop_run)):
        d = copy.deepcopy(res)
        fn(d)
        yield name, d


def main(results_dir=PKG / "results" / "extension", out=PKG / "results" / "extension-validation.json"):
    results_dir, out = Path(results_dir).resolve(), Path(out)
    files = {p: results_dir / p for p in ("results.json", "progress.jsonl", "summary.json")}
    res = json.loads(files["results.json"].read_text())
    progress = [json.loads(line) for line in files["progress.jsonl"].read_text().splitlines() if line.strip()]
    summary = json.loads(files["summary.json"].read_text())

    checks, e = run_checks(res, progress, summary)
    seal = json.loads((PKG / "results" / "freeze.json").read_text())["files"]
    seal_ok = all(sha256(PKG / f) == h for f, h in seal.items())
    checks.append({"name": "sealed files match results/freeze.json hashes", "ok": seal_ok, "detail": f"{len(seal)} files"})

    tests = []
    for name, bad in corruptions(res):
        try:
            bad_checks, _ = run_checks(bad, progress, summary)
            failed = [c["name"] for c in bad_checks if not c["ok"]]
        except (KeyError, ZeroDivisionError, ValueError, IndexError) as exc:
            failed = [f"raised {type(exc).__name__}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {str(f.relative_to(PKG)): sha256(f) for f in files.values()},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": e["R"],
            "R_ci95": e["R_ci95"],
            "gap_NPC2_minus_MPC2": e["gap"],
            "inconclusive": e["inconclusive"],
            "draws_complete": len(e["complete"]),
            "mean_test_ll": e["mean"],
        },
        "not_checked": "models are not retrained; per-run normalization is covered by the unit tests, per PROTOCOL.md Validation scope",
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed {record['passed']}; checks {sum(c['ok'] for c in checks)} of {len(checks)} ok; "
          f"corruptions rejected {sum(t['rejected'] for t in tests)} of {len(tests)}; R {e['R']:.6f}")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
