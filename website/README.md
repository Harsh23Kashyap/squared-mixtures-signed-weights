# website

One static page built with Vite and TypeScript.

- `npm ci`, then `npm run build` (runs build/project_data.py, which copies the 12 draws x 4 models from results/extension/results.json after checking the validation hash, then builds dist/).
- `npm run check` runs build/check_projection.py against the results.
- `npm run preview` serves dist/ on 127.0.0.1.
- `SITE_BASE` sets the base path (default `./`).
- tools/check_export.py checks an exported comparison against data.json.
- UI-SPEC.md, palette.json and UNSLOP_REVIEW.md record the design choices and contrast checks.
