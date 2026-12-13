# Migration verification — 2026-12-13

Compared the live Carrd sites with the local GitHub Pages build in the same
browser at 1280 × 900 and 390 × 844 CSS-pixel viewports.

| Page | Elements compared per viewport | Desktop differences | Mobile differences |
| --- | ---: | ---: | ---: |
| Homepage | 88 | 0 | 0 |
| Gallery | 88 including the hidden home section | 0 | 0 |
| HamWave | 12 | 0 | 0 |
| OGPP | 12 | 0 | 0 |
| VPFM | 13 | 0 | 0 |
| EVM | 15 | 0 | 0 |

For every original element ID, compared its bounding rectangle (x, y, width,
height), computed font family, size, line height, color, and display mode.
Excluded the browser's injected sidebar. Waited for fonts and loaded Gallery's
deferred images before the final comparison. These are DOM/geometry comparisons,
not a claim of byte-identical screenshots across all browsers or devices.

Also visually inspected the homepage, Gallery, and EVM project page, exercised
Gallery navigation and browser back navigation, and verified all 11 Gallery
images load. EVM reported no browser console errors during the inspection.

`python scripts/check.py --fidelity` passed: complete original body DOM, CSS,
JavaScript, and 33 image SHA-256 checksums match the migration baseline, allowing
only the intentional Email/owned-link changes and CSS asset URL relocation.
All 43 local HTML resource/link references resolve. Each of the 33 images passed
Pillow's decode verification. All five runtime scripts passed `node --check`.

Google Fonts, YouTube embeds, paper links, and code repositories retain their
original external destinations. Video playback and availability remain dependent
on YouTube; the migration preserves the exact embed URLs and settings.
