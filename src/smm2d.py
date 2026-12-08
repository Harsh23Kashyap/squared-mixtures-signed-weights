"""Shallow 2D mixtures with spline inputs: MPC, MPC^2, NPC^2 and the extension variant NPC^2-w.

Data generators follow src/datasets/wrappers/artificial.py of
https://github.com/april-tools/squared-npcs@6074a4446fc11311b2ca3bbfd5981afafd841876 (GPL-3.0).
"""
import numpy as np
import torch
from scipy.interpolate import BSpline

torch.set_default_dtype(torch.float64)
MODELS = ("MPC", "MPC2", "NPC2", "NPC2w")


def rings(n, seed, sigma=0.2, radia=(1, 3, 5)):
    rs = np.random.RandomState(seed)
    radia = np.asarray(radia, dtype=float)
    angles = rs.rand(n) * 2 * np.pi
    noise = rs.randn(n) * sigma
    weights = 2 * np.pi * radia
    weights /= weights.sum()
    r = radia[rs.choice(len(radia), n, p=weights)] + noise
    return np.stack([r * np.sin(angles), r * np.cos(angles)], axis=1)


def _rotate(x, a=np.pi / 4):
    o = x.mean(axis=0)
    out = x.copy()
    out[:, 0] = o[0] + np.cos(a) * (x[:, 0] - o[0]) - np.sin(a) * (x[:, 1] - o[1])
    out[:, 1] = o[1] + np.sin(a) * (x[:, 0] - o[0]) + np.cos(a) * (x[:, 1] - o[1])
    return out


def cosine(n, seed, sigma=1.0, xlim=4.0, omega=2.0, alpha=3.0):
    rs = np.random.RandomState(seed)
    x0 = rs.uniform(-xlim, xlim, n)
    x = rs.randn(n, 2)
    x[:, 0] = x0
    x[:, 1] = x[:, 1] * sigma + alpha * np.cos(omega * x0)
    return _rotate(x)


DATASETS = {"rings": rings, "cosine": cosine}


def load(name, seed, n_train=10000):
    """10 000/1 000/2 000 split, standardized with training statistics."""
    n_valid, n_test = n_train // 10, n_train // 5
    x = DATASETS[name](n_train + n_valid + n_test, seed)
    perm = np.random.RandomState(seed).permutation(len(x))
    x = x[perm]
    tr, va, te = x[:n_train], x[n_train:n_train + n_valid], x[n_train + n_valid:]
    mu, sd = tr.mean(axis=0), tr.std(axis=0)
    return [(s - mu) / sd for s in (tr, va, te)]


class SplineBasis:
    """Quadratic B-spline basis with uniform knots, supported on [lo, hi] only.

    Integrals and the Gram matrix use exact Gauss-Legendre quadrature over [lo, hi], so densities integrate to 1 there.
    """

    def __init__(self, lo, hi, n_basis=32, degree=2):
        self.degree, self.lo, self.hi = degree, lo, hi
        inner = np.linspace(lo, hi, n_basis - degree + 1)
        h = inner[1] - inner[0]
        self.t = np.concatenate([inner[0] - h * np.arange(degree, 0, -1), inner, inner[-1] + h * np.arange(1, degree + 1)])
        self.n = n_basis
        gx, gw = np.polynomial.legendre.leggauss(degree + 2)
        pts, wts = [], []
        for a, b in zip(inner[:-1], inner[1:]):
            pts.append((b - a) / 2 * gx + (a + b) / 2)
            wts.append((b - a) / 2 * gw)
        pts, wts = np.concatenate(pts), np.concatenate(wts)
        B = self._design(pts)
        self.gram = torch.tensor(B.T @ (B * wts[:, None]))
        self.integral = torch.tensor(B.T @ wts)

    def _design(self, x):
        x = np.clip(x, self.t[self.degree], np.nextafter(self.t[-self.degree - 1], -np.inf))
        return BSpline.design_matrix(x, self.t, self.degree, extrapolate=False).toarray()

    def __call__(self, x):
        return torch.tensor(self._design(np.asarray(x, dtype=float)))


class Mixture2D(torch.nn.Module):
    def __init__(self, kind, K, bases, seed):
        super().__init__()
        assert kind in MODELS
        g = torch.Generator().manual_seed(seed)
        self.kind, self.bases = kind, bases
        self.w = torch.nn.Parameter(torch.rand(K, generator=g))
        self.a = torch.nn.ParameterList([torch.nn.Parameter(torch.rand(K, b.n, generator=g)) for b in bases])

    def n_params(self):
        return sum(p.numel() for p in self.parameters())

    def _coeffs(self):
        signed_inputs = self.kind == "NPC2"
        return [a if signed_inputs else torch.exp(a) for a in self.a]

    def _weights(self):
        return self.w if self.kind in ("NPC2", "NPC2w") else torch.exp(self.w)

    def log_likelihood(self, feats):
        """feats: list of two basis matrices (N x M). Returns per-sample log density."""
        coeffs, w = self._coeffs(), self._weights()
        if self.kind == "MPC":
            comp = torch.ones(feats[0].shape[0], w.shape[0])
            for B, A, b in zip(feats, coeffs, self.bases):
                comp = comp * (B @ A.T) / (A @ b.integral)
            return torch.log(comp @ torch.softmax(self.w, 0) + 1e-300)
        comp = torch.ones(feats[0].shape[0], w.shape[0])
        G = torch.ones(w.shape[0], w.shape[0])
        for B, A, b in zip(feats, coeffs, self.bases):
            comp = comp * (B @ A.T)
            G = G * (A @ b.gram @ A.T)
        c = comp @ w
        Z = w @ G @ w
        return torch.log(c * c + 1e-300) - torch.log(Z)


def make_bases(splits, n_basis=32, margin=0.01):
    allx = np.concatenate(splits)
    out = []
    for v in range(2):
        lo, hi = allx[:, v].min(), allx[:, v].max()
        pad = margin * (hi - lo)
        out.append(SplineBasis(lo - pad, hi + pad, n_basis))
    return out


def train(kind, K, dataset, data_seed, model_seed, max_epochs=60, patience=10, batch=256, lr=1e-3, return_model=False):
    tr, va, te = load(dataset, data_seed)
    bases = make_bases([tr, va, te])
    feats = [[b(s[:, v]) for v, b in enumerate(bases)] for s in (tr, va, te)]
    torch.manual_seed(model_seed)
    model = Mixture2D(kind, K, bases, model_seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    rng = np.random.RandomState(model_seed)
    best, best_state, wait, epochs = -np.inf, None, 0, 0
    for epoch in range(max_epochs):
        epochs = epoch + 1
        perm = rng.permutation(len(tr))
        for i in range(0, len(tr), batch):
            idx = torch.tensor(perm[i:i + batch])
            loss = -model.log_likelihood([f[idx] for f in feats[0]]).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            v = model.log_likelihood(feats[1]).mean().item()
        if v > best + 1e-3 * abs(best) if np.isfinite(best) else True:
            best, wait = v, 0
            best_state = {k: t.detach().clone() for k, t in model.state_dict().items()}
        else:
            wait += 1
            if wait >= patience:
                break
    model.load_state_dict(best_state)
    with torch.no_grad():
        test = model.log_likelihood(feats[2]).mean().item()
    out = {"model": kind, "K": K, "dataset": dataset, "data_seed": data_seed, "model_seed": model_seed,
            "n_params": model.n_params(), "epochs": epochs, "valid_ll": best, "test_ll": test}
    if return_model:
        out["model_obj"] = model
    return out
