"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    results_path = os.path.join(PKG, "results", "extension", "results.json")
    results = json.load(open(results_path))
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    if data["results_sha256"] != hashlib.sha256(open(results_path, "rb").read()).hexdigest():
        problems.append("results sha256 differs")
    if data["mean_test_ll"] != summary["mean_test_ll"]:
        problems.append("mean_test_ll differs from summary.json")
    if [d["data_seed"] for d in data["draws"]] != results["data_seeds"]:
        problems.append("draw seeds differ")
    for d in data["draws"]:
        for model, row in d["models"].items():
            src = [r for r in results["runs"] if r["data_seed"] == d["data_seed"] and r["model"] == model]
            if len(src) != 1:
                problems.append(f"draw {d['data_seed']} {model}: {len(src)} source runs")
                continue
            for k, v in row.items():
                expected = src[0]["epochs"] >= data["setting"]["epoch_cap"] if k == "at_cap" else src[0][k]
                if v != expected:
                    problems.append(f"draw {d['data_seed']} {model} {k} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
