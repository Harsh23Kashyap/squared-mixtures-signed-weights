"""Sealed extension runner. Checks the seal, refuses to overwrite results, writes one JSONL row per run."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parents[1] / "toolkit"))
import smm2d  # noqa: E402
from prt import integrity  # noqa: E402

DATA_SEEDS = tuple(range(1000, 1012))
MODELS = ("MPC", "MPC2", "NPC2", "NPC2w")
K, DATASET, MAX_EPOCHS, PATIENCE = 4, "rings", 400, 20


def main(out_dir=ROOT / "results" / "extension"):
    changed = integrity.check_seal(str(ROOT))
    if changed:
        sys.exit(f"seal check failed: {changed}")
    out_dir = Path(out_dir)
    if out_dir.exists():
        sys.exit(f"{out_dir} exists; results are never overwritten")
    out_dir.mkdir(parents=True)
    rows = []
    for seed in DATA_SEEDS:
        for kind in MODELS:
            t0 = time.time()
            r = smm2d.train(kind, K, DATASET, seed, seed, max_epochs=MAX_EPOCHS, patience=PATIENCE, return_model=True)
            model = r.pop("model_obj")
            r["n_negative_weights"] = int((model.w.detach() < 0).sum()) if kind in ("NPC2", "NPC2w") else 0
            r["seconds"] = round(time.time() - t0, 2)
            rows.append(r)
            integrity.append_progress(out_dir / "progress.jsonl", r)
    with integrity.open_new(out_dir / "results.json") as f:
        json.dump({"label": "actual local execution", "data_seeds": DATA_SEEDS, "runs": rows}, f, indent=1)


if __name__ == "__main__":
    main()
