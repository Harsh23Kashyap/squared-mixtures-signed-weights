# scripts

- baseline_dev.py: development-slice baseline (rings, K = 4, data seed 42, model seeds 0 to 2).
- discriminating_power.py: the draw count needed for the 0.05-nat floor (results/discriminating-power.json).
- run_extension.py: the sealed extension runner (12 draws x 4 models). Refuses to overwrite its output folder.
- run_extension_with_receipt.py: wraps the runner and writes a receipt.
- rerun_clean.py: clean rerun in the locked venv into results/rerun/extension.
- analyze_extension.py: written after the run; computes the sealed endpoint from the saved results.

The scripts find the toolkit at ../../toolkit from the package folder.
