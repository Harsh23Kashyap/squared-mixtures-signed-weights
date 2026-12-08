# Third-party notices

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), commit 620163e, CC BY 4.0. Its signs list (references/signs.md) was used to review the site design; no code or text from it is copied into the site.
- april-tools/squared-npcs (https://github.com/april-tools/squared-npcs) at commit 6074a4446fc11311b2ca3bbfd5981afafd841876, GNU GPL v3. The data generators in src/smm2d.py follow its src/datasets/wrappers/artificial.py; the models, splines and training loop are a separate implementation.
- Vite (MIT) and TypeScript (Apache 2.0) are build-time dependencies of the site; neither is copied into the package.
- numpy, scipy and torch (BSD-style licenses) and pytest (MIT) are runtime and test dependencies, installed from environment/uv.lock and not copied into the package.

Our code is under the GNU GPL v3 (LICENSE) because src/smm2d.py adapts GPL-3.0 code from april-tools/squared-npcs.
