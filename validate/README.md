# validate

- validate_extension.py: recomputes R, its bootstrap interval, the gap, means, paired differences and counts from results/extension using numpy and the standard library only; it does not import src/smm2d.py. It also runs 5 planted corruptions, which must all be rejected. Usage: `python -B validate/validate_extension.py <results_dir> <new_output.json>`.
- compare_rerun.py: compares results/rerun/extension with results/extension field by field and writes results/rerun.json (refuses to overwrite).
