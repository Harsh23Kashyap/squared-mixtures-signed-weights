import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Model = "MPC" | "MPC2" | "NPC2" | "NPC2w";
interface Run { test_ll: number; valid_ll: number; epochs: number; n_negative_weights: number; n_params: number; at_cap: boolean }
interface Draw { data_seed: number; models: Record<Model, Run> }

const MODELS: Model[] = ["MPC", "MPC2", "NPC2", "NPC2w"];
const LABEL: Record<Model, string> = { MPC: "MPC", MPC2: "MPC²", NPC2: "NPC²", NPC2w: "NPC²-w" };
const PREFS_KEY = "squared-mixtures-ledger";
const SVG_NS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const fmt = (x: number) => x.toFixed(3);
const sign = (d: Draw) => (d.models.NPC2w.test_ll > d.models.MPC2.test_ll ? "+" : "-");

let data: StudyData;
let draws: Draw[] = [];
let prefs = { seed: 0, a: "NPC2w" as Model, b: "MPC2" as Model };
let playback: Playback | undefined;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function marker(model: Model, x: number, y: number): SVGElement {
  const r = 5;
  if (model === "MPC") return svg("circle", { cx: x, cy: y, r, class: "m-open" });
  if (model === "MPC2") return svg("rect", { x: x - r, y: y - r, width: 2 * r, height: 2 * r, class: "m-ink" });
  if (model === "NPC2") return svg("path", { d: `M${x},${y - r - 1} L${x + r + 1},${y + r} L${x - r - 1},${y + r} Z`, class: "m-muted" });
  return svg("path", { d: `M${x},${y - r - 1} L${x + r + 1},${y} L${x},${y + r + 1} L${x - r - 1},${y} Z`, class: "m-accent" });
}

function current(): Draw {
  return draws.find((d) => d.data_seed === prefs.seed) ?? draws[0];
}

function renderSaved(): void {
  const d = draws[0];
  const box = document.querySelector<HTMLElement>("#saved-example")!;
  box.replaceChildren();
  const line = el("p", undefined, "ledger-line");
  line.append(el("span", sign(d), "mark"), el("span", `Draw ${d.data_seed}`, "mono"));
  box.append(line);
  const list = el("dl", undefined, "pair-list");
  for (const m of MODELS) list.append(el("dt", LABEL[m]), el("dd", fmt(d.models[m].test_ll), "mono"));
  box.append(list);
  box.append(el("p", `Test log-likelihood on held-out points. NPC²-w ${d.models.NPC2w.test_ll > d.models.MPC2.test_ll ? "beat" : "trailed"} MPC² on this draw.`, "note"));
}

function renderChart(): void {
  const chart = document.querySelector<SVGSVGElement>("#chart")!;
  chart.replaceChildren();
  const all = draws.flatMap((d) => MODELS.map((m) => d.models[m].test_ll));
  const lo = Math.floor(Math.min(...all) * 20) / 20;
  const hi = Math.ceil(Math.max(...all) * 20) / 20;
  const W = 560, left = 96, right = 28, top = 28, row = 26;
  const H = top + row * draws.length + 8;
  chart.setAttribute("viewBox", `0 0 ${W} ${H}`);
  chart.setAttribute("width", String(W));
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  for (let t = lo; t <= hi + 1e-9; t += 0.05) {
    chart.append(svg("line", { x1: x(t), x2: x(t), y1: top - 6, y2: H - 8, class: "grid" }));
    chart.append(svg("text", { x: x(t), y: top - 12, class: "tick", "text-anchor": "middle" }, t.toFixed(2)));
  }
  draws.forEach((d, i) => {
    const y = top + row * i + row / 2;
    const g = svg("g", { class: d.data_seed === prefs.seed ? "row selected" : "row" });
    g.append(svg("rect", { x: 0, y: y - row / 2, width: W, height: row, class: "band" }));
    g.append(svg("text", { x: 8, y: y + 4, class: `sign ${sign(d) === "+" ? "plus" : "minus"}` }, sign(d)));
    g.append(svg("text", { x: 24, y: y + 4, class: "tick" }, String(d.data_seed)));
    const vals = MODELS.map((m) => x(d.models[m].test_ll));
    g.append(svg("line", { x1: Math.min(...vals), x2: Math.max(...vals), y1: y, y2: y, class: "span" }));
    for (const m of MODELS) g.append(marker(m, x(d.models[m].test_ll), y));
    chart.append(g);
  });
}

function renderList(): void {
  const list = document.querySelector<HTMLElement>("#draw-list")!;
  list.replaceChildren();
  for (const d of draws) {
    const b = el("button", undefined, "draw");
    b.type = "button";
    b.dataset.seed = String(d.data_seed);
    b.setAttribute("aria-pressed", String(d.data_seed === prefs.seed));
    b.setAttribute("aria-label", `Draw ${d.data_seed}, NPC²-w ${sign(d) === "+" ? "ahead of" : "behind"} MPC²`);
    b.append(el("span", sign(d), "mark"), el("span", `Draw ${d.data_seed}`, "mono"));
    b.addEventListener("click", () => select(d.data_seed));
    list.append(b);
  }
}

function renderEvidence(): void {
  const d = current();
  document.querySelector("#evidence-title")!.textContent = `Draw ${d.data_seed}: evidence per model`;
  const table = document.querySelector<HTMLTableElement>("#evidence")!;
  table.replaceChildren();
  const head = el("tr");
  for (const h of ["Model", "Test log-lik.", "Valid log-lik.", "Epochs", "Negative weights"]) {
    const th = el("th", h); th.scope = "col"; head.append(th);
  }
  table.append(el("thead"));
  table.tHead!.append(head);
  const body = el("tbody");
  for (const m of MODELS) {
    const r = d.models[m];
    const tr = el("tr", undefined, m === "NPC2w" ? "ours" : "");
    const th = el("th", LABEL[m]); th.scope = "row"; tr.append(th);
    tr.append(el("td", fmt(r.test_ll), "mono"), el("td", fmt(r.valid_ll), "mono"), el("td", r.at_cap ? `${r.epochs} (cap)` : String(r.epochs), "mono"), el("td", String(r.n_negative_weights), "mono"));
    body.append(tr);
  }
  table.append(body);
}

function comparison() {
  const d = current();
  const a = d.models[prefs.a].test_ll, b = d.models[prefs.b].test_ll;
  const wins = draws.filter((x) => x.models[prefs.a].test_ll > x.models[prefs.b].test_ll).length;
  return { d, a, b, diff: a - b, wins };
}

function renderCompare(): void {
  const { d, diff, wins } = comparison();
  const out = document.querySelector<HTMLElement>("#compare-result")!;
  const exportBtn = document.querySelector<HTMLButtonElement>("#export")!;
  if (prefs.a === prefs.b) {
    out.textContent = "Pick two different models to compare.";
    exportBtn.disabled = true;
    return;
  }
  exportBtn.disabled = false;
  out.textContent = `On draw ${d.data_seed}, ${LABEL[prefs.a]} minus ${LABEL[prefs.b]} is ${diff >= 0 ? "+" : ""}${fmt(diff)} nats. Across all ${draws.length} draws, ${LABEL[prefs.a]} is ahead in ${wins} of ${draws.length}.`;
}

function renderAll(): void {
  renderList();
  renderChart();
  renderEvidence();
  renderCompare();
}

function select(seed: number): void {
  prefs.seed = seed;
  writePrefs(PREFS_KEY, prefs);
  renderAll();
}

function setupControls(): void {
  for (const id of ["#model-a", "#model-b"] as const) {
    const s = document.querySelector<HTMLSelectElement>(id)!;
    s.replaceChildren(...MODELS.map((m) => { const o = el("option", LABEL[m]); o.value = m; return o; }));
    s.value = id === "#model-a" ? prefs.a : prefs.b;
    s.addEventListener("change", () => {
      if (id === "#model-a") prefs.a = s.value as Model; else prefs.b = s.value as Model;
      writePrefs(PREFS_KEY, prefs);
      renderCompare();
    });
  }
  document.querySelector("#export")!.addEventListener("click", () => {
    const { d, a, b, diff, wins } = comparison();
    downloadJson(`squared-mixtures-draw-${d.data_seed}-${prefs.a}-vs-${prefs.b}.json`, {
      setting: data.setting,
      data_seed: d.data_seed,
      model_a: prefs.a,
      model_b: prefs.b,
      test_ll_a: a,
      test_ll_b: b,
      difference: diff,
      a_ahead_draws: wins,
      draws_total: draws.length,
    }, data, ["C3", "C4", "C9"]);
  });
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const hideMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; state.hidden = reducedMotion.matches; };
  hideMotion();
  reducedMotion.addEventListener("change", hideMotion);
  playback = new Playback(draws.length, 900, (i) => select(draws[i].data_seed), (s) => { state.textContent = s; });
  playBtn.addEventListener("click", () => playback!.play());
  pauseBtn.addEventListener("click", () => playback!.pause());
}

function render(loaded: StudyData): void {
  data = loaded;
  draws = (loaded.draws as Draw[]) ?? [];
  if (draws.length === 0) throw new Error("no draws");
  const saved = readPrefs(PREFS_KEY, { seed: draws[0].data_seed, a: "NPC2w", b: "MPC2" });
  prefs = {
    seed: draws.some((d) => d.data_seed === saved.seed) ? saved.seed : draws[0].data_seed,
    a: MODELS.includes(saved.a as Model) ? (saved.a as Model) : "NPC2w",
    b: MODELS.includes(saved.b as Model) ? (saved.b as Model) : "MPC2",
  };
  renderSaved();
  if (!playback) setupControls();
  renderAll();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    render(await loadData());
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
