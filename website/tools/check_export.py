"""Check an exported draw comparison against the site's data.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    exp = json.load(open(path))
    data = json.load(open(next(p for p in CANDIDATES if os.path.exists(p))))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own hash")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim ids missing or unknown")
    draw = next((d for d in data["draws"] if d["data_seed"] == exp.get("data_seed")), None)
    a, b = exp.get("model_a"), exp.get("model_b")
    if draw is None or a not in draw["models"] or b not in draw["models"] or a == b:
        problems.append("draw or models not found")
    else:
        if exp["test_ll_a"] != draw["models"][a]["test_ll"] or exp["test_ll_b"] != draw["models"][b]["test_ll"]:
            problems.append("test log-likelihoods differ from data.json")
        if abs(exp["difference"] - (exp["test_ll_a"] - exp["test_ll_b"])) > 1e-12:
            problems.append("difference is not a minus b")
        wins = sum(d["models"][a]["test_ll"] > d["models"][b]["test_ll"] for d in data["draws"])
        if exp["a_ahead_draws"] != wins or exp["draws_total"] != len(data["draws"]):
            problems.append("draw counts differ")
        if exp.get("setting") != data["setting"]:
            problems.append("setting differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
