"use strict";

const $ = (id) => document.getElementById(id);
const state = { implementation: "demo", demo_preset: "sequence16", demo_variant: "base", case: "sequence", mode: "causal", window: 4,
  length: 16, seed: 7, selected_query: 15, value_overrides: {} };
let editPosition = 3;
let currentResult = null;
let currentStage = "weights";
let requestId = 0;
let activeController = null;
let debounceTimer = null;
let refreshTimer = null;
let loading = false;
let implementationFile = "student.py";
let demoPresets = [];

const stageInfo = {
  inputs: ["Inputs: Query, Key and Value", "Queries describe what to retrieve. Keys determine the match; values supply the content to combine.", "Q, K: [T, d_k]   ·   V: [T, d_v]   ·   visualized batch = 0"],
  scores: ["Matching: Scaled dot products", "Rows are queries and columns are keys. A higher score means a stronger match. A dash means the local implementation skipped this position.", "S = (Q @ Kᵀ) / √d_k"],
  mask: ["Visibility: Masked scores", "Set inaccessible positions to −∞ before softmax. Their final attention weights are zero.", "S_masked[i, j] = S[i, j] if allowed, otherwise −∞"],
  weights: ["Attention weights", "Apply softmax across each row to distribute a query’s attention over the keys. Click a row to explore it.", "A[i, :] = softmax(S_masked[i, :])"],
  output: ["Weighted retrieval: Output", "Each output is a weighted sum of visible values. The panel below expands every contribution for the selected query.", "O[i, :] = Σⱼ A[i, j] × V[j, :]"],
};

function node(tag, className, content) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (content !== undefined) element.textContent = content;
  return element;
}

function fmt(value, digits = 4) {
  if (value === null) return "−∞";
  if (typeof value !== "number" || !Number.isFinite(value)) return String(value ?? "—");
  if (value === 0 || Math.abs(value) >= 0.001) return Number(value.toFixed(digits)).toString();
  return value.toExponential(2);
}

function vector(values, digits = 3) {
  return values.length === 1 ? fmt(values[0], digits) : `[${values.map((value) => fmt(value, digits)).join(", ")}]`;
}

function implementationLabel() {
  return state.implementation === "student" ? `Student · ${implementationFile}` : "Demo · Saved example";
}

function checkButtonLabel() { return "Run optional self-checks"; }

function syncDemoChoices() {
  const preset = demoPresets.find((item) => item.id === state.demo_preset);
  if (!preset) return;
  if (!preset.variants.some((item) => item.id === state.demo_variant)) state.demo_variant = "base";
  if (!preset.windows.includes(state.window)) state.window = preset.windows[0];
  state.case = preset.case;
  state.length = preset.length;
  state.selected_query = Math.min(state.selected_query, preset.length - 1);
  $("demo-variant").replaceChildren(...preset.variants.map((item) => {
    const option = node("option", "", item.label); option.value = item.id; return option;
  }));
  $("demo-variant").value = state.demo_variant;
  $("demo-window").replaceChildren(...preset.windows.map((value) => {
    const option = node("option", "", String(value)); option.value = value; return option;
  }));
  $("demo-window").value = state.window;
  $("demo-title").textContent = preset.label;
}

function syncControls() {
  const isDemo = state.implementation === "demo";
  if (isDemo) syncDemoChoices();
  $("demo-controls").hidden = !isDemo;
  $("demo-panel").hidden = !isDemo;
  $("student-case-controls").hidden = isDemo;
  $("demo-window-control").hidden = !isDemo || state.mode !== "window";
  $("auto-refresh").disabled = isDemo;
  $("refresh-note").hidden = isDemo;
  if (isDemo) { clearInterval(refreshTimer); $("auto-refresh").checked = false; }
  $("run-button").textContent = isDemo ? "Reload saved example" : "Run code again";
  $("case-select").value = state.case;
  $("window-control").hidden = isDemo || state.mode !== "window";
  $("records-controls").hidden = isDemo || state.case !== "records";
  $("random-controls").hidden = isDemo || state.case !== "random";
  $("length-controls").hidden = isDemo || state.case === "records";
  $("sequence-controls").hidden = isDemo || state.case !== "sequence";
  $("length-number").min = state.case === "sequence" ? 4 : 3;
  $("sequence-length").min = state.case === "sequence" ? 4 : 3;
  $("case-note").textContent = state.case === "sequence"
    ? "Keys repeat A, B, C, D. The last query matches distant and nearby records; a local window excludes distant matches."
    : state.case === "records" ? "Optional debugging only. The required tasks use the shared long-sequence inputs."
    : "Random Q, K and V help test behavior beyond the constructed example.";
  $("window-number").value = state.window;
  $("window-size").value = state.window;
  $("length-number").value = state.length;
  $("sequence-length").value = state.length;
  $("implementation-note").textContent = state.implementation === "student"
    ? `Each request reloads ${implementationFile}. The plots show this file's actual computation.`
    : "Saved example data. Select Student to run and inspect your own code.";
}

function setLoading(value) {
  loading = value;
  document.querySelector(".workspace").classList.toggle("is-loading", value);
  $("run-button").setAttribute("aria-busy", String(value));
  if (value) {
    $("status-dot").className = "status-dot loading";
    $("status-text").textContent = `${implementationLabel()} · Computing…`;
  }
}

function scheduleRun() {
  clearTimeout(debounceTimer);
  // Invalidate an older response as soon as the settings change.
  requestId += 1;
  if (activeController) activeController.abort();
  setLoading(true);
  debounceTimer = setTimeout(runAttention, 180);
}

async function runAttention() {
  clearTimeout(debounceTimer);
  if (activeController) activeController.abort();
  activeController = new AbortController();
  const thisRequest = ++requestId;
  setLoading(true);
  const request = { ...state, value_overrides: state.case !== "random" ? state.value_overrides : {} };
  try {
    const response = await fetch("/api/attention", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request), signal: activeController.signal,
    });
    const result = await response.json();
    if (thisRequest !== requestId) return;
    if (!response.ok || !result.ok) {
      showError(result.error || { type: `HTTP ${response.status}`, message: "The computation request did not succeed." });
      return;
    }
    currentResult = result;
    $("error-panel").hidden = true;
    $("results").hidden = false;
    $("status-dot").className = "status-dot";
    $("status-text").textContent = `${implementationLabel()} · Computed · ${result.labels.length} positions`;
    $("status-time").textContent = `Loaded at ${new Date().toLocaleTimeString("en-GB", { hour12: false })}`;
    renderResult();
  } catch (error) {
    if (error.name === "AbortError" || thisRequest !== requestId) return;
    showError({ type: "ConnectionError", message: `Could not load results. Check that the local server is still running.\n${error.message}` });
  } finally {
    if (thisRequest === requestId) setLoading(false);
  }
}

function showError(error) {
  currentResult = null;
  $("results").hidden = true;
  $("matrix-view").replaceChildren();
  $("contribution-list").replaceChildren();
  $("selected-output").textContent = "";
  $("visible-keys").textContent = "";
  $("weight-sum").textContent = "";
  $("demo-output").textContent = "—";
  $("demo-future-weight").textContent = "—";
  $("error-panel").hidden = false;
  const unfinished = error.type === "NotImplementedError";
  $("error-title").textContent = unfinished ? "This component is not complete yet" : "This computation did not succeed";
  $("error-message").textContent = `${error.type || "Error"}: ${error.message || String(error)}`;
  $("status-dot").className = "status-dot error";
  $("status-text").textContent = `${implementationLabel()} · ${unfinished ? "Awaiting implementation" : "Computation failed"}`;
  $("status-time").textContent = "";
}

function numberTable(values, labels, heading) {
  const block = node("div", "matrix-block");
  if (heading) {
    const title = node("h4", "", heading);
    title.append(node("span", "", `[${values.length}, ${values[0]?.length || 0}]`));
    block.append(title);
  }
  const scroll = node("div", "matrix-scroll");
  const table = node("table", "number-table");
  table.setAttribute("aria-label", heading || "Output matrix");
  const head = node("thead");
  const headRow = node("tr");
  headRow.append(node("th", "", "Position"));
  (values[0] || []).forEach((_, index) => headRow.append(node("th", "", `d${index}`)));
  head.append(headRow);
  table.append(head);
  const body = node("tbody");
  values.forEach((row, index) => {
    const tr = node("tr", index === state.selected_query ? "selected-row" : "");
    tr.append(node("th", "", labels[index]));
    row.forEach((value) => tr.append(node("td", "", fmt(value))));
    body.append(tr);
  });
  table.append(body);
  scroll.append(table);
  block.append(scroll);
  return block;
}

function heatmap(values, useMask, weights) {
  const result = currentResult;
  const scroll = node("div", "matrix-scroll");
  const table = node("table", `attention-table${values.length > 8 ? " compact" : ""}`);
  table.setAttribute("aria-label", weights ? "Attention weights heatmap" : "Attention scores heatmap");
  const head = node("thead");
  const headerRow = node("tr");
  headerRow.append(node("th", "", "Q ↓ / K →"));
  result.labels.forEach((label) => headerRow.append(node("th", "", label)));
  head.append(headerRow);
  table.append(head);
  const finiteValues = values.flat().filter((value) => typeof value === "number" && Number.isFinite(value));
  const minimum = weights ? 0 : Math.min(...finiteValues);
  const maximum = weights ? 1 : Math.max(...finiteValues);
  const body = node("tbody");
  values.forEach((row, query) => {
    const tr = node("tr", query === state.selected_query ? "selected-row" : "");
    tr.append(node("th", "", result.labels[query]));
    row.forEach((value, key) => {
      const masked = useMask && !result.allowed[query][key];
      const td = node("td");
      const uncomputed = !useMask && value === null;
      const button = node("button", `heat-cell${masked || uncomputed ? " masked" : ""}`, masked ? (weights ? "×" : "−∞") : uncomputed ? "—" : fmt(value, values.length > 8 ? 2 : 3));
      button.type = "button";
      button.dataset.query = query;
      button.dataset.key = key;
      const intensity = Math.min(1, Math.max(0, (value - minimum) / (maximum - minimum || 1)));
      button.style.backgroundColor = `rgb(${Math.round(240 - 201 * intensity)}, ${Math.round(245 - 143 * intensity)}, ${Math.round(233 - 150 * intensity)})`;
      button.style.color = intensity > 0.57 ? "#ffffff" : "#214539";
      const scoreLabel = result.scores[query][key] === null ? "not computed" : fmt(result.scores[query][key], 5);
      const detail = `Query ${result.labels[query]} → Key ${result.labels[key]} | score ${scoreLabel} | weight ${fmt(result.weights[query][key], 6)}${result.allowed[query][key] ? "" : " | masked"}`;
      button.title = detail;
      button.setAttribute("aria-label", detail);
      button.setAttribute("aria-pressed", String(query === state.selected_query));
      button.addEventListener("mouseenter", () => { $("cell-detail").textContent = detail; });
      button.addEventListener("focus", () => { $("cell-detail").textContent = detail; });
      button.addEventListener("click", () => selectQuery(query));
      td.append(button);
      tr.append(td);
    });
    body.append(tr);
  });
  table.append(body);
  scroll.append(table);
  return scroll;
}

function renderStage() {
  if (!currentResult) return;
  const result = currentResult;
  const [title, description, formula] = stageInfo[currentStage];
  $("stage-title").textContent = title;
  $("stage-description").textContent = description;
  $("stage-formula").textContent = formula;
  document.querySelectorAll("[data-stage]").forEach((button) => {
    const selected = button.dataset.stage === currentStage;
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
  });
  $("matrix-view").setAttribute("aria-labelledby", `stage-${currentStage}`);
  const view = $("matrix-view");
  view.replaceChildren();
  if (currentStage === "inputs") {
    const grid = node("div", "input-matrices");
    [["Q · Query", result.q], ["K · Key", result.k], ["V · Value", result.v]].forEach(([label, values]) => grid.append(numberTable(values, result.labels, label)));
    view.append(grid);
  } else if (currentStage === "output") {
    view.append(numberTable(result.output, result.labels, "O · Output"));
  } else {
    const values = currentStage === "scores" ? result.scores : currentStage === "mask" ? result.masked_scores : result.weights;
    view.append(heatmap(values, currentStage !== "scores", currentStage === "weights"));
  }
  $("heatmap-legend").hidden = currentStage !== "weights";
  $("cell-detail").hidden = currentStage === "inputs" || currentStage === "output";
  $("cell-detail").textContent = "Click a row to select a query. Hover over a cell to inspect its values.";
}

function renderQuery() {
  const result = currentResult;
  const query = state.selected_query;
  const allowed = result.allowed[query];
  const weights = result.weights[query];
  $("query-select").replaceChildren(...result.labels.map((label, index) => {
    const option = node("option", "", label);
    option.value = index;
    option.selected = index === query;
    return option;
  }));
  $("visible-keys").textContent = result.labels.filter((_, index) => allowed[index]).join(" · ");
  $("weight-sum").textContent = fmt(weights.reduce((sum, value) => sum + value, 0), 6);
  $("selected-output").textContent = vector(result.output[query]);
  $("demo-query-label").textContent = `${result.labels[query]} output · ${state.mode}`;
  $("demo-output").textContent = vector(result.output[query]);
  $("demo-future-weight").textContent = `${fmt(weights.slice(query + 1).reduce((sum, value) => sum + value, 0) * 100, 2)}%`;
  const list = $("contribution-list");
  list.replaceChildren();
  const heading = node("div", "contribution-head");
  ["Key", "Attention weight", "Value", "Weight × Value"].forEach((text) => heading.append(node("span", "", text)));
  list.append(heading);
  result.labels.forEach((label, key) => {
    const row = node("div", `contribution-row${allowed[key] ? "" : " blocked"}`);
    const labelElement = node("span", "contribution-label");
    labelElement.append(node("span", "key-dot"), document.createTextNode(label));
    row.append(labelElement);
    const barCell = node("div", "weight-bar-cell");
    const track = node("div", "weight-track");
    const fill = node("div", "weight-fill");
    fill.style.width = `${Math.max(0, Math.min(100, weights[key] * 100))}%`;
    track.append(fill);
    barCell.append(track, node("span", "weight-value", `${(weights[key] * 100).toFixed(1)}%`));
    const contribution = result.v[key].map((value) => value * weights[key]);
    row.append(barCell, node("span", "vector", vector(result.v[key])), node("span", "vector", vector(contribution)));
    list.append(row);
  });
  $("reconstruction-note").textContent = state.implementation === "demo"
    ? "Output and intermediate matrices come from this saved example."
    : "Output above is returned by your code. Contribution rows display its recorded weights and input Values.";

}

function renderResult() {
  const result = currentResult;
  state.selected_query = Math.min(state.selected_query, result.labels.length - 1);
  $("shape-summary").textContent = `T=${result.labels.length} · d_k=${result.q[0].length} · d_v=${result.v[0].length}`;
  renderStage();
  renderQuery();
  renderValueEditor();
}

function renderValueEditor() {
  if (state.case !== "sequence" || !currentResult) return;
  editPosition = Math.min(editPosition, currentResult.labels.length - 1);
  $("edit-position").replaceChildren(...currentResult.labels.map((label, index) => {
    const option = node("option", "", label);
    option.value = index;
    option.selected = index === editPosition;
    return option;
  }));
  if (document.activeElement !== $("sequence-value")) {
    $("sequence-value").value = currentResult.v[editPosition][0];
  }
}

function selectQuery(query) {
  state.selected_query = Number(query);
  // All rows are returned, so selection can update instantly without rerunning code.
  if (currentResult) {
    renderStage();
    renderQuery();
  }
}

async function runChecks() {
  const button = $("grade-button");
  button.disabled = true;
  button.textContent = `Checking ${implementationFile}…`;
  $("grade-panel").hidden = false;
  $("grade-total").textContent = "";
  $("grade-note").textContent = "Running published examples. This does not produce an official score.";
  $("grade-items").replaceChildren();
  try {
    const response = await fetch("/api/self-check", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    const result = await response.json();
    if (!response.ok || result.error) throw new Error(result.error?.message || `HTTP ${response.status}`);
    $("grade-total").textContent = `${result.passed} of ${result.checked} examples passed`;
    $("grade-note").textContent = `Checks for ${implementationFile}. ${result.note}`;
    result.items.forEach((item) => {
      const row = node("div", `grade-row${item.passed ? "" : " failed"}`);
      const detail = node("div", "", item.title);
      detail.append(node("small", "", item.message));
      row.append(node("span", "grade-marker", item.passed ? "+" : "−"), detail, node("code", "", item.passed ? "Passed" : "Failed"));
      $("grade-items").append(row);
    });
  } catch (error) {
    $("grade-note").textContent = `Could not complete self-checks: ${error.message}`;
  } finally {
    button.disabled = false; button.textContent = checkButtonLabel();
  }
}

$("demo-preset").addEventListener("change", (event) => {
  state.demo_preset = event.target.value; state.demo_variant = "base";
  state.selected_query = demoPresets.find((item) => item.id === state.demo_preset).length - 1;
  state.value_overrides = {}; syncControls(); scheduleRun();
});
$("demo-variant").addEventListener("change", (event) => { state.demo_variant = event.target.value; scheduleRun(); });
$("demo-window").addEventListener("change", (event) => { state.window = Number(event.target.value); scheduleRun(); });

$("implementation").addEventListener("change", (event) => {
  state.implementation = event.target.value;
  // Clear the previous view before running another implementation.
  $("results").hidden = true;
  $("error-panel").hidden = true;
  currentResult = null;
  syncControls();
  scheduleRun();
});
$("case-select").addEventListener("change", (event) => {
  state.case = event.target.value;
  if (state.case === "sequence") state.length = Math.max(4, state.length);
  state.selected_query = (state.case === "records" ? 3 : state.length) - 1;
  state.value_overrides = {};
  ["value-a", "value-b", "value-c"].forEach((id, index) => { $(id).value = 10 * (index + 1); });
  syncControls();
  scheduleRun();
});
document.querySelectorAll('input[name="mode"]').forEach((input) => input.addEventListener("change", () => {
  state.mode = input.value;
  syncControls();
  scheduleRun();
}));
["window-size", "window-number"].forEach((id) => $(id).addEventListener("input", (event) => {
  if (event.target.value === "" || !event.target.validity.valid) return;
  state.window = Number(event.target.value);
  syncControls();
  scheduleRun();
}));
["sequence-length", "length-number"].forEach((id) => $(id).addEventListener("input", (event) => {
  if (event.target.value === "" || !event.target.validity.valid) return;
  const wasLast = state.selected_query === state.length - 1;
  state.length = Number(event.target.value);
  state.selected_query = wasLast ? state.length - 1 : Math.min(state.selected_query, state.length - 1);
  state.value_overrides = Object.fromEntries(Object.entries(state.value_overrides).filter(([key]) => Number(key) < state.length));
  syncControls();
  scheduleRun();
}));
$("random-seed").addEventListener("input", (event) => {
  if (event.target.value === "" || !event.target.validity.valid) return;
  state.seed = Number(event.target.value);
  scheduleRun();
});
["value-a", "value-b", "value-c"].forEach((id, index) => $(id).addEventListener("input", (event) => {
  if (event.target.value === "" || !Number.isFinite(Number(event.target.value))) return;
  state.value_overrides[String(index)] = [Number(event.target.value)];
  scheduleRun();
}));
$("reset-values").addEventListener("click", () => {
  ["value-a", "value-b", "value-c"].forEach((id, index) => {
    $(id).value = (index + 1) * 10;
    state.value_overrides[String(index)] = [(index + 1) * 10];
  });
  scheduleRun();
});
$("edit-position").addEventListener("change", (event) => {
  editPosition = Number(event.target.value);
  if (currentResult) $("sequence-value").value = currentResult.v[editPosition][0];
});
$("sequence-value").addEventListener("input", (event) => {
  if (event.target.value === "" || !Number.isFinite(Number(event.target.value))) return;
  state.value_overrides[String(editPosition)] = [Number(event.target.value)];
  scheduleRun();
});
$("reset-sequence").addEventListener("click", () => {
  state.value_overrides = {};
  scheduleRun();
});
$("query-select").addEventListener("change", (event) => selectQuery(event.target.value));
$("run-button").addEventListener("click", runAttention);
$("grade-button").addEventListener("click", runChecks);
$("auto-refresh").addEventListener("change", (event) => {
  clearInterval(refreshTimer);
  if (event.target.checked) refreshTimer = setInterval(() => { if (!loading) runAttention(); }, 1500);
});
document.querySelectorAll("[data-stage]").forEach((button) => {
  button.addEventListener("click", () => { currentStage = button.dataset.stage; renderStage(); });
  button.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    const tabs = Array.from(document.querySelectorAll("[data-stage]"));
    const index = tabs.indexOf(button);
    const next = event.key === "Home" ? 0 : event.key === "End" ? tabs.length - 1 : (index + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
    tabs[next].click();
    tabs[next].focus();
  });
});
async function initialize() {
  try {
    const response = await fetch("/api/config");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const config = await response.json();
    implementationFile = config.student_file;
    demoPresets = config.demo_presets;
    $("demo-preset").replaceChildren(...demoPresets.map((item) => {
      const option = node("option", "", item.label); option.value = item.id; return option;
    }));
    $("demo-preset").value = state.demo_preset;
    $("implementation").value = state.implementation;
    $("grade-button").textContent = checkButtonLabel();
    syncControls();
    await runAttention();
  } catch (error) {
    showError({ type: "ConnectionError", message: `Could not load the local lab configuration. ${error.message}` });
  }
}
initialize();
