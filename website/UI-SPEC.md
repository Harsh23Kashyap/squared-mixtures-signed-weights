# UI spec: squared mixtures on rings

## Audience and job

A researcher in probabilistic modelling who opens the page for two minutes. The job: see what the paper showed about subtractive mixtures, what we reproduced on one 2D setting, what our extension measured and why it is inconclusive, then pick one data draw and check the per-model numbers behind the summary.

## Research object and direction

The paper's object is a mixture that may subtract: components carry signed weights, and squaring keeps the density non-negative. The page borrows the look of a signed ledger on paper. Each data draw is one ledger line; models are entries on it; the margin carries a plus or minus mark for the sign of NPC²-w minus MPC² on that draw. Character: exact, sparing, a little warm. World: a lab notebook page with ruled lines and sienna ink.

## Type pairing

- Headings and body: Iowan Old Style, then Palatino, Georgia, serif (system stacks, no downloads).
- Labels and controls: Avenir Next, then Helvetica Neue, sans-serif.
- Figures, seeds and model names in tables: Menlo, then SF Mono, monospace, with tabular figures.
- Weights 400 and 500 only. Sizes: 1rem body, 0.875rem labels, 1.25rem section heads, 2rem page title.

## Palette and contrast

Every pair is in palette.json with its kind; all text pairs are at least 4.5:1 and all line and mark pairs at least 3:1, in light and dark.

- Light: page #f6f4ee, sheet #fffdf8, ink #1f1d1a, muted #5a554c, rule #8a8478, accent #985810.
- Dark: page #1a1815, sheet #24211d, ink #ece8df, muted #b3ada1, rule #8f897d, accent #e3a95e.
- The accent marks our extension model (NPC²-w) and the selected draw only. Other models are ink or muted marks with different shapes, so the chart does not rely on colour.

## Spacing

4px grid. Steps used: 4, 8, 12, 16, 24, 32, 48. Sheet padding 24, page edge 24 (16 under 40rem). Section gap 48, inside a section 16.

## Layout archetype

Signed ledger split. First screen: the question, the paper's result and our finding with denominators on the left; on the right one saved draw (seed 1000) as a ledger line with its four test log-likelihoods and its margin mark, plus the action "Inspect this draw". Then the paper half and our half, each under a heading that names its setting. Then the one application view: draw list, evidence sheet, two-model compare, export. Then closed disclosures for methods, limits, evidence, sources and licenses.

## Signature visualisation

One measured chart inside the application view: 12 rows, one per data draw, with the four models placed on a shared test log-likelihood axis (MPC open circle, MPC² filled square, NPC² filled triangle, NPC²-w filled accent diamond), and a plus or minus mark in the left margin. The selected draw's row gets a sheet band. Values come from the validated per-run results projected into data.json.

## Control states

Draw buttons: default, hover (sheet step), focus ring 3px, selected (aria-pressed, accent left rule). Model selects for compare: native selects, 44px. Export button: default and disabled while no draw is selected. Error state: plain sentence with Retry.

## Motion

One user-started step-through of the 12 draws ("Step through draws"), 900 ms per step, finite (stops at the last draw), pausable, paused when the tab is hidden, and replaced by a jump to the last draw under reduced motion, where the play button is hidden.

## Copy tone

Plain sentences with denominators. No exclamation marks, no hype. Sentence-case labels. Model names as the paper writes them: MPC, MPC², NPC², and our NPC²-w.

## References and the decision each informed

1. The paper's Figure H.1 (arXiv 2310.00724v3): models compared at equal parameter count on 2D sets; decided to show all four models on one shared axis per draw instead of bars.
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided on one accent used for one model, no gradients, no uppercase tracked labels, weights 400 and 500.
3. Cleveland and McGill style dot plots for paired comparisons: decided on a dot strip per draw rather than a grouped bar chart.
4. Paper lab notebooks with ruled lines: decided on hairline rules between draw rows and a sienna ink accent.
