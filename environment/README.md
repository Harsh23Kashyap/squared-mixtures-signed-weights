# Environment

Fresh machine setup (needs uv; no network data downloads):

```
cd environment
uv sync --python 3.11
cd ..
environment/.venv/bin/python -m pytest -q tests
```

uv.lock pins every package; pyproject.toml lists the direct pins (numpy 1.26.4, scipy 1.13.1, torch 2.2.2, pytest 8.3.3). Scripts in scripts/ import the toolkit from ../../toolkit relative to the package folder.
