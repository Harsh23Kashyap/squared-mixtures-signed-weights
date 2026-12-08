"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
MODELS = ["MPC", "MPC2", "NPC2", "NPC2w"]
RUN_FIELDS = ("test_ll", "valid_ll", "epochs", "n_negative_weights", "n_params")
EPOCH_CAP = 400


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def project_draws(results):
    draws = []
    for seed in results["data_seeds"]:
        runs = {r["model"]: r for r in results["runs"] if r["data_seed"] == seed}
        assert sorted(runs) == sorted(MODELS), f"draw {seed} incomplete"
        models = {m: {k: runs[m][k] for k in RUN_FIELDS} for m in MODELS}
        for m in MODELS:
            models[m]["at_cap"] = runs[m]["epochs"] >= EPOCH_CAP
        draws.append({"data_seed": seed, "models": models})
    return draws


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    results = json.load(open(os.path.join(PKG, "results", "extension", "results.json")))
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "setting": {"dataset": "rings", "K": 4, "n_params": 260, "epoch_cap": EPOCH_CAP},
        "draws": project_draws(results),
        "mean_test_ll": summary["mean_test_ll"],
        "results_sha256": sha256(os.path.join(PKG, "results", "extension", "results.json")),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
