import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_extension  # noqa: E402


def test_refuses_existing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    with pytest.raises(SystemExit, match="never overwritten"):
        run_extension.main(tmp_path)


def test_refuses_broken_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal check failed"):
        run_extension.main(tmp_path / "new")
    assert not (tmp_path / "new").exists()


def test_cohort_is_disjoint_from_development():
    ledger = (ROOT / "results" / "exposure-ledger.md").read_text()
    assert all(str(s) not in ledger for s in run_extension.DATA_SEEDS)
    assert len(run_extension.DATA_SEEDS) == 12
