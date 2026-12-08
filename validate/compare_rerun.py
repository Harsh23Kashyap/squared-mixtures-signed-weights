"""Compares the clean rerun with the sealed run by the PROTOCOL.md Rerun tolerance rule.

Every test log-likelihood within 1e-6 nats and R within 1e-6; timings excluded.
Writes results/rerun.json once (exclusive mode). Does not import the producer code.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_extension import MODELS, endpoint  # noqa: E402

PKG = Path(__file__).resolve().parents[1]
TOL_LL, TOL_R = 1e-6, 1e-6
EXACT = ("model", "K", "dataset", "data_seed", "model_seed", "n_params", "epochs", "n_negative_weights")


def main():
    first = json.loads((PKG / "results/extension/results.json").read_text())["runs"]
    again = json.loads((PKG / "results/rerun/extension/results.json").read_text())["runs"]
    diffs = []
    if len(first) != len(again):
        diffs.append(f"run count {len(first)} vs {len(again)}")
    max_ll = 0.0
    for a, b in zip(first, again):
        tag = f"{a['data_seed']}/{a['model']}"
        for k in EXACT:
            if a[k] != b[k]:
                diffs.append(f"{tag} {k}: {a[k]} vs {b[k]}")
        for k in ("test_ll", "valid_ll"):
            d = abs(a[k] - b[k])
            max_ll = max(max_ll, d) if k == "test_ll" else max_ll
            if d > TOL_LL:
                diffs.append(f"{tag} {k}: {a[k]} vs {b[k]} (diff {d:.3e})")
    e1, e2 = endpoint(first), endpoint(again)
    r_diff = abs(e1["R"] - e2["R"])
    if r_diff > TOL_R:
        diffs.append(f"R: {e1['R']} vs {e2['R']} (diff {r_diff:.3e})")
    record = {
        "label": "clean rerun",
        "environment": "existing locked venv environment/.venv (uv.lock, no rebuild); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "PYTHONNOUSERSITE=1, PYTHONPYCACHEPREFIX, XDG_CACHE_HOME and TORCH_HOME set to an empty temp folder",
        "commands": [
            "cd toolkit && python3 -m prt heavy -- python3 <pkg>/scripts/rerun_clean.py",
            "<pkg>/environment/.venv/bin/python -B validate/compare_rerun.py",
        ],
        "methods_rerun": list(MODELS),
        "rerun_dir": "results/rerun/extension",
        "compared": [f"runs[*].{k}" for k in EXACT] + ["runs[*].test_ll", "runs[*].valid_ll", "primary.R"],
        "excluded_fields": ["runs[*].seconds"],
        "tolerances": {"runs[*].test_ll": TOL_LL, "runs[*].valid_ll": TOL_LL, "primary.R": TOL_R, "integer and label fields": "exact"},
        "max_test_ll_abs_diff": max_ll,
        "R_first": e1["R"], "R_rerun": e2["R"], "R_abs_diff": r_diff,
        "matched": not diffs,
        "differences": diffs,
    }
    with open(PKG / "results" / "rerun.json", "x") as f:
        json.dump(record, f, indent=1)
    print(f"matched {record['matched']}; {len(diffs)} differences; max test LL diff {max_ll:.3e}; R diff {r_diff:.3e}")


if __name__ == "__main__":
    main()
