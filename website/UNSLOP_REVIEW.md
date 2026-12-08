# Unslop review

Signs list: Unslop by Damir Sokolovsky, references/signs.md at commit 620163e, CC BY 4.0. Screenshots viewed as images: qa/screenshots/desktop-home.png, qa/screenshots/phone-text-250.png (cropped to the reproduction section) and qa/screenshots/tablet-text-200.png (cropped to the extension section); 3 of 3 allowed.

## Audit by group

- Surfaces and color: no gradients, glows, blobs or glass. One neutral paper ramp; the accent (#985810) marks only NPC²-w, the selected draw, the margin signs, links and the export button. No sign found.
- Type: headings at weight 500, sentence-case labels, one number format (three decimals, tabular mono). No sign found.
- Icons: none used; model markers are four plain shapes so the chart does not rely on colour. No sign found.
- Spacing: 4px steps only (4 to 48). No sign found.
- Copy: no exclamation marks, hype words or greeting headline; every result carries its denominator. No sign found.
- Components: one chart with one highlight colour and muted grid, not repeated per card. No sign found.
- Landing and hero: asymmetric split, one action link, no badges or social proof. No sign found.
- Motion: one user-started, finite step-through; no pulse, parallax or load animations. No sign found.
- Template look: the page is tinted toward a notebook page with sienna ink and the signed margin marks come from the paper's subtraction, so it does not fall back to the grey template.

## Fixes made after viewing

1. The axis label at the right end of the chart touched the edge on desktop: right padding raised from 16 to 28.
2. At 200% text "K = 4" split across lines in two headings: the spaces are now non-breaking in all 5 places.
3. Earlier QA run (kept in qa/history): the hidden loading status was squeezed at 200% and 250% text, the title overflowed the phone at 250% and layout shift was 0.204 on mobile. Fixed by hiding the status after load, a 1.5rem title under 40rem and a full-height main.

## Result

QA rerun after the fixes: 39 of 39 checks pass. Both enlarged-text screenshots read in one column without clipped words.
