import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import smm2d  # noqa: E402


def _grid_mass(model, bases, n=400):
    xs = [np.linspace(b.t[b.degree], b.t[-b.degree - 1] - 1e-9, n) for b in bases]
    X, Y = np.meshgrid(*xs, indexing="ij")
    feats = [bases[0](X.ravel()), bases[1](Y.ravel())]
    with torch.no_grad():
        dens = torch.exp(model.log_likelihood(feats)).numpy().reshape(n, n)
    return np.trapz(np.trapz(dens, xs[1], axis=1), xs[0])


def test_every_model_normalizes():
    splits = smm2d.load("rings", 7, n_train=500)
    bases = smm2d.make_bases(splits, n_basis=12)
    for kind in smm2d.MODELS:
        model = smm2d.Mixture2D(kind, 3, bases, seed=1)
        if kind in ("NPC2", "NPC2w"):
            with torch.no_grad():
                model.w.uniform_(-1, 1)
                if kind == "NPC2":
                    model.a[0].uniform_(-1, 1)
        assert abs(_grid_mass(model, bases) - 1.0) < 1e-2, kind


def test_parameter_parity():
    splits = smm2d.load("cosine", 3, n_train=200)
    bases = smm2d.make_bases(splits)
    counts = {k: smm2d.Mixture2D(k, 4, bases, 0).n_params() for k in smm2d.MODELS}
    assert len(set(counts.values())) == 1 and counts["MPC"] == 4 + 2 * 4 * 32


def test_data_is_deterministic():
    a, b = smm2d.load("rings", 11, n_train=100), smm2d.load("rings", 11, n_train=100)
    assert all(np.array_equal(x, y) for x, y in zip(a, b))
