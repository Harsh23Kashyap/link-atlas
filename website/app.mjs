import { weights, ranking, validateMatrix } from "./math.mjs";
const $ = (id) => document.getElementById(id),
  NS = "http://www.w3.org/2000/svg";
let index,
  bundle,
  currentRow,
  request = 0,
  chosen = 0,
  timer = null,
  localReceipt = null;
const controls = ["scene", "variant", "model", "direction"];
const motion = matchMedia("(prefers-reduced-motion: reduce)"),
  tabStorage = new Map();
const storage = {
  get(key) {
    if (tabStorage.has(key)) return tabStorage.get(key);
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  },
  set(key, value) {
    try {
      localStorage.setItem(key, value);
      tabStorage.delete(key);
      return true;
    } catch {
      tabStorage.set(key, value);
      return false;
    }
  },
};
function scalePreference() {
  const value = storage.get("link-atlas-scale") || "1";
  const scale = ["1", "1.15", "1.3"].includes(value) ? value : "1";
  $("scale").value = scale;
  document.documentElement.style.setProperty("--font-scale", scale);
}
function availability(ready) {
  for (const id of [
    "threshold",
    "play",
    "reference",
    "save",
    "cancel",
    "export",
  ])
    $(id).disabled = !ready;
}
scalePreference();
const read = () => ({
  scene: $("scene").value,
  variant: $("variant").value,
  model: $("model").value,
  direction: $("direction").value,
  threshold: Number($("threshold").value) / 100,
  move: chosen,
});
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const ids = (xs) =>
  xs.length
    ? xs.map((i) => `M${String(i + 1).padStart(2, "0")}`).join(", ")
    : "none";
function svg(tag, attrs, text) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}
function stop() {
  if (timer !== null) {
    clearTimeout(timer);
    timer = null;
  }
  $("play").textContent = motion.matches
    ? "Step threshold"
    : "Sweep thresholds";
}
function drawGraph(matrix, scores, selection, t) {
  const g = $("graph");
  g.querySelectorAll(":scope > g").forEach((x) => x.remove());
  const layer = svg("g", {}),
    n = matrix.length,
    x = (i) => 36 + (i * 828) / (n - 1),
    y = 80;
  for (let i = 0; i < n; i++)
    for (let j = i + 1; j < n; j++) {
      const w = Math.max(0, (matrix[i][j] - t) / (1 - t));
      if (w <= 0) continue;
      const active = i === chosen || j === chosen;
      const path = svg("path", {
        d: `M${x(i)},${y} L${(x(i) + x(j)) / 2},${y + (x(j) - x(i)) / 2} L${x(j)},${y}`,
        fill: "none",
        stroke: active ? "#225e83" : "#425d6a",
        "stroke-opacity": active ? 0.4 + 0.6 * w : 0.08 + 0.3 * w,
        "stroke-width": active ? 2 : 1,
      });
      layer.append(path);
    }
  for (let i = 0; i < n; i++) {
    const max = Math.max(...scores, 1e-12);
    layer.append(
      svg("rect", {
        x: x(i) - 5,
        y: y - 12 - (42 * scores[i]) / max,
        width: 10,
        height: (42 * scores[i]) / max,
        fill: selection.includes(i) ? "#225e83" : "#8296a1",
      }),
    );
    layer.append(
      svg("circle", {
        cx: x(i),
        cy: y,
        r: i === chosen ? 8 : 5,
        fill: i === chosen ? "#225e83" : "#213b49",
      }),
    );
    layer.append(
      svg("text", { x: x(i), y: 18, "text-anchor": "middle" }, String(i + 1)),
    );
  }
  g.append(layer);
}
function drawCurve(rows) {
  const g = $("curve");
  g.querySelectorAll(":scope > g").forEach((x) => x.remove());
  const layer = svg("g", {}),
    max = Math.max(...rows.map((r) => r.scores[chosen]), 0.01);
  for (const v of [0, 0.5, 1]) {
    const y = 160 - v * 128;
    layer.append(
      svg("line", {
        x1: 80,
        x2: 860,
        y1: y,
        y2: y,
        stroke: "#8296a1",
        "stroke-width": 1,
      }),
    );
    layer.append(
      svg("text", { x: 0, y: y + 6 }, (v * max).toFixed(max < 0.1 ? 3 : 2)),
    );
  }
  const pts = rows.map((r) => [
    80 + ((r.threshold - 0.2) / 0.3) * 780,
    160 - (r.scores[chosen] / max) * 128,
  ]);
  layer.append(
    svg("polyline", {
      points: pts.map((p) => p.join(",")).join(" "),
      fill: "none",
      stroke: "#225e83",
      "stroke-width": 3,
    }),
  );
  rows.forEach((r, i) => {
    const [x, y] = pts[i];
    layer.append(svg("circle", { cx: x, cy: y, r: 5, fill: "#225e83" }));
    layer.append(
      svg(
        "text",
        { x, y: 196, "text-anchor": "middle" },
        r.threshold.toFixed(2),
      ),
    );
  });
  g.append(layer);
}
function noteKey() {
  return `link-atlas-note:${bundle.episode.id}`;
}
function loadNote() {
  $("note").value = bundle ? storage.get(noteKey()) || "" : "";
  $("note-status").textContent = "";
}
function render() {
  if (!bundle) return;
  const focusedMove = document.activeElement?.dataset.move;
  const state = read(),
    data = bundle.evaluation[state.model][state.direction],
    matrix = bundle.matrices[state.model],
    scores = weights(matrix, state.direction, state.threshold),
    rank = ranking(scores),
    move = bundle.episode.moves[chosen];
  if (
    localReceipt &&
    (localReceipt.threshold !== state.threshold ||
      localReceipt.direction !== state.direction)
  )
    clearLocal();
  $("threshold-value").textContent = state.threshold.toFixed(2);
  $("trace-title").textContent =
    `${bundle.episode.scene.replaceAll("-", " ")} / ${bundle.episode.variant}`;
  const stable = data.interval_stable
    ? "Same selected set at every evaluated interval candidate."
    : "Selected set changes within the declared threshold range.";
  $("verdict").textContent =
    `${stable} ${data.interval_guaranteed.length} moves guaranteed in the top three across those candidates.`;
  drawGraph(matrix, scores, rank.selected, state.threshold);
  $("move-id").textContent = `Move ${move.id}`;
  $("move-text").textContent = move.text;
  const pos = rank.order.indexOf(chosen) + 1;
  $("move-proof").textContent =
    `Current score ${scores[chosen].toFixed(4)} · rank ${pos}. ${rank.guaranteed.includes(chosen) ? "Guaranteed in the current top three." : "Not guaranteed in the current top three."} ${data.interval_guaranteed.includes(chosen) ? "Guaranteed across all evaluated interval candidates." : "Not guaranteed across the full evaluated range."} ${rank.zero ? "Current selected set includes zero-score moves." : ""} ${rank.boundaryTie ? "Boundary tie: index order breaks the tie." : ""}`;
  $("moves").replaceChildren();
  rank.order.forEach((i, k) => {
    const b = document.createElement("button");
    b.className = "move";
    b.dataset.move = String(i);
    b.setAttribute("aria-pressed", String(i === chosen));
    b.setAttribute(
      "aria-label",
      `Move ${i + 1}: ${bundle.episode.moves[i].text}`,
    );
    b.innerHTML = `<b>${String(i + 1).padStart(2, "0")}</b><span class="move-name">${esc(bundle.episode.moves[i].text)}<small>${scores[i].toFixed(3)} · rank ${k + 1}${rank.selected.includes(i) ? " · selected" : ""}${rank.guaranteed.includes(i) ? " · guaranteed" : ""}</small></span>`;
    b.addEventListener("click", () => {
      stop();
      chosen = i;
      render();
    });
    $("moves").append(b);
  });
  if (focusedMove !== undefined)
    $("moves")
      .querySelector(`[data-move="${focusedMove}"]`)
      ?.focus({ preventScroll: true });
  drawCurve(data.grid);
  $("score-rows").innerHTML = data.grid
    .map((r) => {
      const order = r.scores
        .map((_, i) => i)
        .sort((a, b) => r.scores[b] - r.scores[a] || a - b);
      return `<tr><td>${r.threshold.toFixed(2)}</td><td>${r.scores[chosen].toFixed(4)}</td><td>${order.indexOf(chosen) + 1}</td><td>${r.guaranteed.includes(chosen) ? "Yes" : "No"}</td></tr>`;
    })
    .join("");
  $("interval-summary").textContent =
    `${data.interval.length} candidates. Guaranteed across candidates: ${ids(data.interval_guaranteed)}. Seven-point grid missed a change: ${data.grid_missed_change ? "yes" : "no"}.`;
  $("interval-rows").innerHTML = data.interval
    .map(
      (r) =>
        `<tr><td>${r.threshold.toFixed(8)}</td><td>${ids(r.selected)}</td><td>${ids(r.guaranteed)}</td></tr>`,
    )
    .join("");
}
async function load() {
  const origin = document.activeElement?.id;
  stop();
  availability(false);
  const token = ++request;
  bundle = null;
  $("review").hidden = true;
  $("status").textContent = "Loading and checking the saved trace…";
  $("retry").hidden = true;
  try {
    if (!index) {
      const r = await fetch("data.json", { cache: "no-store" });
      if (!r.ok) throw Error("index");
      const candidate = await r.json();
      if (!Array.isArray(candidate.cases) || candidate.cases.length !== 24)
        throw Error("schema");
      index = candidate;
      const scenes = [...new Set(index.cases.map((x) => x.scene))];
      $("scene").replaceChildren(
        ...scenes.map((s) => new Option(s.replaceAll("-", " "), s)),
      );
      for (const id of controls) $(id).disabled = false;
    }
    const row = index.cases.find(
      (c) => c.scene === $("scene").value && c.variant === $("variant").value,
    );
    if (!row) throw Error("case");
    const r = await fetch(row.file, { cache: "no-store" });
    if (!r.ok) throw Error("payload");
    const body = await r.arrayBuffer(),
      hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", body))]
        .map((v) => v.toString(16).padStart(2, "0"))
        .join("");
    if (hash !== row.sha256) throw Error("hash");
    const got = JSON.parse(new TextDecoder().decode(body));
    if (
      got.episode?.id !== row.id ||
      got.episode.moves.length !== 12 ||
      !got.matrices.minilm ||
      !got.evaluation.minilm
    )
      throw Error("schema");
    if (token !== request) return;
    bundle = got;
    currentRow = row;
    chosen = 0;
    $("status").textContent = "Saved trace verified.";
    $("review").hidden = false;
    loadNote();
    render();
    availability(true);
    if (origin && document.activeElement === document.body)
      $(origin === "retry" ? "scene" : origin)?.focus({ preventScroll: true });
  } catch {
    if (token !== request) return;
    $("status").textContent =
      "The saved trace could not be verified. Retry loading, or choose another trace.";
    $("retry").hidden = false;
  }
}
function download(name, receipt) {
  const blob = new Blob([JSON.stringify(receipt, null, 2) + "\n"], {
      type: "application/json",
    }),
    a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
for (const id of ["scene", "variant"]) $(id).addEventListener("change", load);
for (const id of ["model", "direction"])
  $(id).addEventListener("change", () => {
    stop();
    render();
  });
$("threshold").addEventListener("input", () => {
  stop();
  render();
});
$("reference").addEventListener("click", () => {
  stop();
  $("threshold").value = "35";
  render();
});
$("retry").addEventListener("click", load);
$("scale").addEventListener("change", () => {
  storage.set("link-atlas-scale", $("scale").value);
  scalePreference();
});
$("note").addEventListener("focus", stop);
$("save").addEventListener("click", () => {
  stop();
  if (!bundle) return;
  $("note-status").textContent = storage.set(noteKey(), $("note").value)
    ? "Note saved for this trace in this browser."
    : "Note kept in this tab until you reload or close it. Browser storage is unavailable; export a copy.";
});
$("cancel").addEventListener("click", () => {
  stop();
  loadNote();
  $("note-status").textContent = "Restored the saved note for this trace.";
});
$("export").addEventListener("click", () => {
  stop();
  if (!bundle) return;
  const state = read();
  download(`link-atlas-${bundle.episode.id}.json`, {
    kind: "saved authored-study review",
    selection: state,
    source: currentRow,
    freeze: index.freeze,
    note: $("note").value,
    episode: bundle.episode,
    current_scores: weights(
      bundle.matrices[state.model],
      state.direction,
      state.threshold,
    ),
    saved_evaluation: bundle.evaluation[state.model][state.direction],
    limits: index.summary.limits,
  });
  $("note-status").textContent =
    "Your browser should download this selection and your current note as JSON.";
});
motion.addEventListener("change", stop);
$("play").addEventListener("click", () => {
  if (!bundle) return;
  if (timer !== null) {
    stop();
    return;
  }
  if (motion.matches) {
    $("threshold").value = String(
      Number($("threshold").value) >= 50
        ? 20
        : Number($("threshold").value) + 5,
    );
    render();
    $("status").textContent = "Reduced motion: advanced one threshold step.";
    return;
  }
  let n = 20;
  const step = () => {
    if (document.hidden) {
      stop();
      return;
    }
    $("threshold").value = String(n);
    render();
    n += 5;
    if (n > 50) {
      stop();
      return;
    }
    timer = setTimeout(step, 220);
  };
  $("play").textContent = "Stop sweep";
  step();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (!entries[0].isIntersecting) stop();
}).observe($("desk"));
function clearLocal() {
  $("local-result").hidden = true;
  $("local-error").textContent = "";
  localReceipt = null;
}
$("matrix").addEventListener("input", clearLocal);
$("clear").addEventListener("click", clearLocal);
$("calculate").addEventListener("click", () => {
  stop();
  clearLocal();
  try {
    if ($("matrix").value.length > 40000)
      throw Error("Use at most 40,000 input characters.");
    let raw;
    try {
      raw = JSON.parse($("matrix").value);
    } catch {
      throw Error(
        "Enter valid JSON with a matrix array and optional labels array.",
      );
    }
    if (!raw || typeof raw !== "object" || Array.isArray(raw))
      throw Error(
        "Enter a JSON object with a matrix array and optional labels.",
      );
    const data = validateMatrix(raw),
      state = read(),
      scores = weights(data.matrix, state.direction, state.threshold),
      r = ranking(scores);
    localReceipt = {
      kind: "user-supplied local numerical example",
      ...data,
      threshold: state.threshold,
      direction: state.direction,
      scores,
      ranking: r,
      limits: [
        "not embedded in this browser",
        "not validated as a realizable embedding Gram matrix",
        "no human importance ground truth",
      ],
    };
    $("local-verdict").textContent =
      `Threshold ${state.threshold.toFixed(2)} / ${state.direction}links. ${r.zero} selected moves have zero score. ${r.boundaryTie ? "Boundary tie: index order breaks the tie." : ""}`;
    $("local-rows").replaceChildren(
      ...r.order.map((i) => {
        const p = document.createElement("p");
        p.textContent = `${i + 1}. ${data.labels[i]} · ${scores[i].toFixed(4)}${r.selected.includes(i) ? " · selected" : ""}${r.guaranteed.includes(i) ? " · guaranteed" : ""}`;
        return p;
      }),
    );
    $("local-result").hidden = false;
  } catch (e) {
    $("local-error").textContent = e.message;
  }
});
$("local-export").addEventListener("click", () => {
  stop();
  if (localReceipt) download("link-atlas-local-review.json", localReceipt);
});
for (const id of ["threshold", "direction"])
  $(id).addEventListener("input", clearLocal);
stop();
load();
