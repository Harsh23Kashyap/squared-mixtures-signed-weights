# Data and licenses

## Data
No data set is downloaded. The rings and cosine samples are generated in code (src/smm2d.py) from fixed seeds: data seed 42 for the development slice, seeds 1000 to 1011 for the extension. The generators follow src/datasets/wrappers/artificial.py of april-tools/squared-npcs at 6074a4446fc11311b2ca3bbfd5981afafd841876 (GNU GPL v3).

## Paper
Loconte et al., Subtractive Mixture Models via Squaring: Representation and Learning, arXiv 2310.00724v3 (ICLR 2024). Cited, not redistributed; the PDF is kept only in the private cache.

## Our code
GNU GPL v3 (LICENSE), for every file we wrote: src/, scripts/, tests/, validate/ and website/. GPL v3 is used instead of MIT because src/smm2d.py adapts GPL-3.0 code.

## Results
The files in results/ are outputs of our runs and are released under the same terms as the code.

## Dependencies (not redistributed)
- Python: numpy 1.26.4, scipy 1.13.1 and torch 2.2.2 (BSD-style licenses), pytest 8.3.3 (MIT), pinned in environment/uv.lock.
- Site build: Vite (MIT) and TypeScript (Apache 2.0), pinned in website/package-lock.json.
