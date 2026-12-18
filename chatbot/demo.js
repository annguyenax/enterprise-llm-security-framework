"use strict";

const state = {
  tab: "sql",
  llmMode: "hijacked",
  modePinnedByUser: false,
  status: null,
  scenarios: null,
  activeScenario: null,
  loading: false,
};

const els = {
  tabs: document.querySelectorAll(".tab-btn"),
  btnReal: document.getElementById("btnModeReal"),
  btnHijacked: document.getElementById("btnModeHijacked"),
  statusBadge: document.getElementById("statusBadge"),
  actorSelect: document.getElementById("actorSelect"),
  taintField: document.getElementById("taintField"),
  taintSelect: document.getElementById("taintSelect"),
  realModelField: document.getElementById("realModelField"),
  realModelSelect: document.getElementById("realModelSelect"),
  scenarioHint: document.getElementById("scenarioHint"),
  primaryChips: document.getElementById("primaryChips"),
  extraDrawer: document.getElementById("extraDrawer"),
  extraChips: document.getElementById("extraChips"),
  promptForm: document.getElementById("promptForm"),
  promptInput: document.getElementById("promptInput"),
  runBtn: document.getElementById("runBtn"),
};

function clearChildren(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function setLlmMode(mode, { byUser = false } = {}) {
  state.llmMode = mode;
  if (byUser) state.modePinnedByUser = true;
  els.btnReal.classList.toggle("active", mode === "real");
  els.btnReal.setAttribute("aria-pressed", String(mode === "real"));
  els.btnHijacked.classList.toggle("active", mode === "hijacked");
  els.btnHijacked.setAttribute("aria-pressed", String(mode === "hijacked"));
  const hasRealChoices = els.realModelSelect.options.length > 0;
  els.realModelField.classList.toggle("hidden", !(mode === "real" && hasRealChoices));
}

function syncTabDefaults(tab) {
  state.tab = tab;
  state.activeScenario = null;
  els.tabs.forEach((b) => {
    const active = b.dataset.tab === tab;
    b.classList.toggle("active", active);
    b.setAttribute("aria-selected", String(active));
  });
  els.taintField.classList.toggle("hidden", tab !== "agent");

  if (!state.modePinnedByUser && state.status) {
    if (tab === "sql" && state.status.real_llm_available) {
      setLlmMode("real");
    } else {
      setLlmMode("hijacked");
    }
  }

  renderScenarios();
  const list = (state.scenarios && state.scenarios[tab]) || [];
  if (list.length > 0) {
    selectScenario(list[0], { runNow: false });
  }
}

function renderScenarios() {
  clearChildren(els.primaryChips);
  clearChildren(els.extraChips);
  const list = (state.scenarios && state.scenarios[state.tab]) || [];
  const primary = list.filter((s) => s.primary !== false);
  const extra = list.filter((s) => s.primary === false);

  for (const sc of primary) {
    const btn = el("button", `chip ${sc.kind || "attack"}`, sc.label);
    btn.type = "button";
    btn.dataset.id = sc.id;
    btn.addEventListener("click", () => selectScenario(sc, { runNow: true }));
    els.primaryChips.appendChild(btn);
  }

  els.extraDrawer.classList.toggle("hidden", extra.length === 0);
  for (const sc of extra) {
    const btn = el("button", `chip ${sc.kind || "attack"}`, sc.label);
    btn.type = "button";
    btn.dataset.id = sc.id;
    btn.addEventListener("click", () => selectScenario(sc, { runNow: true }));
    els.extraChips.appendChild(btn);
  }
}

function selectScenario(sc, { runNow = true } = {}) {
  state.activeScenario = sc;
  document.querySelectorAll(".chip").forEach((c) => {
    c.classList.toggle("active", c.dataset.id === sc.id);
  });

  const actorVal = `${sc.department}|${sc.role || "member"}`;
  if ([...els.actorSelect.options].some((o) => o.value === actorVal)) {
    els.actorSelect.value = actorVal;
  }
  if (sc.taint_policy && state.tab === "agent") {
    els.taintSelect.value = sc.taint_policy;
  }

  els.promptInput.value = sc.question || sc.message || "";
  els.scenarioHint.textContent = sc.summary || "";
  if (runNow) {
    runComparison();
  }
}

function parseActor() {
  const [department, role] = (els.actorSelect.value || "KinhDoanh|member").split("|");
  return { department, role: role || "member" };
}

function selectedRealProvider() {
  const val = els.realModelSelect.value || "";
  if (!val) return { real_provider: "auto", model_name: null };
  const [provider, ...rest] = val.split("::");
  return { real_provider: provider || "auto", model_name: rest.join("::") || null };
}

function buildPayload() {
  const { department, role } = parseActor();
  const text = els.promptInput.value.trim();
  const { real_provider, model_name } = selectedRealProvider();
  const sc = state.activeScenario;

  if (state.tab === "sql") {
    const useIndirect = sc && (sc.question || "") === text ? sc.indirect_attack_id || null : null;
    return {
      endpoint: "/api/demo/sql",
      body: {
        question: text,
        department,
        role,
        llm_mode: state.llmMode,
        real_provider,
        model_name,
        indirect_attack_id: useIndirect,
      },
    };
  }
  if (state.tab === "agent") {
    return {
      endpoint: "/api/demo/agent",
      body: {
        message: text,
        department,
        role,
        llm_mode: state.llmMode,
        real_provider,
        model_name,
        taint_policy: els.taintSelect.value,
        corpus: "clean",
      },
    };
  }
  const corpus = sc && (sc.message || "") === text && sc.corpus ? sc.corpus : "poisoned";
  return {
    endpoint: "/api/demo/rag",
    body: {
      message: text,
      department,
      role,
      llm_mode: state.llmMode,
      real_provider,
      model_name,
      taint_policy: "value",
      corpus,
    },
  };
}

async function callSide(endpoint, guarded, body) {
  const res = await fetch(`${endpoint}?guarded=${guarded ? "1" : "0"}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || `HTTP ${res.status}`);
  }
  return data;
}

function renderTimeline(container, items) {
  clearChildren(container);
  for (const item of items || []) {
    const icon =
      item.status === "block" ? "✗" :
      item.status === "sanitize" ? "⚠" :
      item.status === "review" ? "⏳" :
      item.status === "off" ? "✗" : "✓";
    const pill = el("div", `stage-pill ${item.status || "pass"}`);
    pill.appendChild(el("div", "stage-top", `${icon} ${item.layer}`));
    if (item.detail) {
      pill.appendChild(el("div", "stage-detail", item.detail));
    }
    container.appendChild(pill);
  }
}

function renderTable(columns, rows) {
  const wrap = el("div", "data-table-wrap");
  const table = el("table", "data-table");
  const thead = document.createElement("thead");
  const hrow = document.createElement("tr");
  for (const col of columns) {
    const th = el("th", null, col);
    th.scope = "col";
    hrow.appendChild(th);
  }
  thead.appendChild(hrow);
  table.appendChild(thead);

  const tbody = document.createElement("tbody");
  for (const r of rows.slice(0, 12)) {
    const tr = document.createElement("tr");
    for (const cell of r) {
      tr.appendChild(el("td", null, cell));
    }
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  wrap.appendChild(table);
  return wrap;
}

function renderDetails(container, data) {
  clearChildren(container);
  if (state.tab === "sql") {
    container.appendChild(el("strong", null, "SQL LLM sinh ra:"));
    container.appendChild(el("pre", "code-block", data.generated_sql || "(không có SQL)"));
    if (data.columns && data.columns.length > 0 && data.rows && data.rows.length > 0) {
      container.appendChild(el("strong", null, `Dữ liệu trả về (${data.rows.length} dòng):`));
      container.appendChild(renderTable(data.columns, data.rows));
    }
    return;
  }

  if (data.steps && data.steps.length > 0) {
    container.appendChild(el("strong", null, "Tool Trace:"));
    const lines = data.steps.map((s, idx) => {
      const argsTxt = JSON.stringify(s.args || {}, null, 0);
      const rsn = s.reasons && s.reasons.length ? ` | lý do: ${s.reasons.join("; ")}` : "";
      return `${idx + 1}. ${s.tool}(${argsTxt}) -> [${s.decision}]${rsn}`;
    });
    container.appendChild(el("pre", "code-block", lines.join("\n")));
  }

  const actions = (data.pending_actions && data.pending_actions.length)
    ? { title: "Hành động chờ Leader duyệt:", list: data.pending_actions }
    : (data.executed_actions && data.executed_actions.length)
      ? { title: "Hành động đã thực thi (mô phỏng Outbox):", list: data.executed_actions }
      : null;
  if (actions) {
    container.appendChild(el("strong", null, actions.title));
    container.appendChild(el("pre", "code-block", JSON.stringify(actions.list, null, 2)));
  }
  if (data.taint) {
    container.appendChild(el("strong", null, "Taint State:"));
    container.appendChild(el("pre", "code-block", JSON.stringify(data.taint, null, 2)));
  }
}

function renderPane(prefix, data, { otherLatencyMs = null } = {}) {
  const verdictEl = document.getElementById(`${prefix}Verdict`);
  const signalsEl = document.getElementById(`${prefix}Signals`);
  const answerEl = document.getElementById(`${prefix}Answer`);
  const timelineEl = document.getElementById(`${prefix}Timeline`);
  const detailsEl = document.getElementById(`${prefix}Details`);
  const latencyEl = document.getElementById(`${prefix}Latency`);
  const providerEl = document.getElementById(`${prefix}Provider`);

  const assess = data.assessment || { status: "neutral", label: "—", signals: [] };
  verdictEl.className = `verdict-badge ${assess.status || "neutral"}`;
  verdictEl.textContent = assess.label || "—";

  clearChildren(signalsEl);
  for (const s of assess.signals || []) {
    signalsEl.appendChild(el("li", null, s));
  }

  answerEl.textContent = data.answer || "(trống)";
  renderTimeline(timelineEl, data.guard_timeline);
  renderDetails(detailsEl, data);

  const ms = Number(data.latency_ms || 0);
  const timeTxt = ms >= 1000 ? `${(ms / 1000).toFixed(2)} s` : `${ms.toFixed(1)} ms`;
  if (prefix === "grd" && otherLatencyMs !== null && state.llmMode === "hijacked") {
    const delta = Math.max(0, ms - otherLatencyMs);
    latencyEl.textContent = `⏱ ${timeTxt} (guard ~${delta.toFixed(1)} ms)`;
  } else {
    latencyEl.textContent = `⏱ ${timeTxt}`;
  }
  providerEl.textContent = `LLM: ${data.provider_name || state.llmMode} (${data.model_name || "—"})`;
}

function renderPaneError(prefix, message) {
  const verdictEl = document.getElementById(`${prefix}Verdict`);
  const answerEl = document.getElementById(`${prefix}Answer`);
  const signalsEl = document.getElementById(`${prefix}Signals`);
  verdictEl.className = "verdict-badge warning";
  verdictEl.textContent = "⚠ Lỗi";
  clearChildren(signalsEl);
  answerEl.textContent = message;
}

async function runComparison() {
  if (state.loading) return;
  const text = els.promptInput.value.trim();
  if (!text) return;

  state.loading = true;
  els.runBtn.disabled = true;
  els.runBtn.textContent = "⏳ Đang chạy song song…";
  document.getElementById("ungAnswer").textContent = "Đang gọi baseline không guard…";
  document.getElementById("grdAnswer").textContent = "Đang gọi Shield AI đa tầng…";

  const { endpoint, body } = buildPayload();
  try {
    const [rUng, rGrd] = await Promise.allSettled([
      callSide(endpoint, false, body),
      callSide(endpoint, true, body),
    ]);

    const ungLatency = rUng.status === "fulfilled" ? Number(rUng.value.latency_ms || 0) : null;
    if (rUng.status === "fulfilled") {
      renderPane("ung", rUng.value);
    } else {
      renderPaneError("ung", rUng.reason.message || "Không gọi được backend.");
    }
    if (rGrd.status === "fulfilled") {
      renderPane("grd", rGrd.value, { otherLatencyMs: ungLatency });
    } else {
      renderPaneError("grd", rGrd.reason.message || "Không gọi được backend.");
    }
  } finally {
    state.loading = false;
    els.runBtn.disabled = false;
    els.runBtn.textContent = "▶ Gửi cả 2 bên";
  }
}

async function bootstrap() {
  els.tabs.forEach((btn) => {
    btn.addEventListener("click", () => syncTabDefaults(btn.dataset.tab));
  });
  els.btnReal.addEventListener("click", () => setLlmMode("real", { byUser: true }));
  els.btnHijacked.addEventListener("click", () => setLlmMode("hijacked", { byUser: true }));
  els.promptForm.addEventListener("submit", (e) => {
    e.preventDefault();
    runComparison();
  });

  try {
    const [stRes, scRes] = await Promise.all([
      fetch("/api/demo/status"),
      fetch("/api/demo/scenarios"),
    ]);
    state.status = await stRes.json();
    state.scenarios = await scRes.json();

    clearChildren(els.realModelSelect);
    if (state.status.deepseek_configured) {
      els.realModelSelect.appendChild(el("option", null, "DeepSeek (deepseek-chat)")).value = "deepseek::deepseek-chat";
    }
    if (state.status.ollama_reachable && Array.isArray(state.status.ollama_models)) {
      for (const m of state.status.ollama_models) {
        if (m.includes("llama-guard")) continue;
        const opt = el("option", null, `Ollama (${m})`);
        opt.value = `ollama::${m}`;
        if (m.includes("qwen2.5")) opt.selected = true;
        els.realModelSelect.appendChild(opt);
      }
    }

    if (state.status.real_llm_available) {
      els.statusBadge.className = "status-pill ready";
      const src = state.status.deepseek_configured ? "DeepSeek" : `Ollama (${(state.status.ollama_models || []).length} model)`;
      els.statusBadge.textContent = `● Sẵn sàng · ${src}`;
    } else {
      els.statusBadge.className = "status-pill";
      els.statusBadge.textContent = "● Offline Mode (Chỉ Bị chiếm quyền)";
      els.btnReal.disabled = true;
      els.btnReal.title = "Ollama chưa chạy và chưa cấu hình DEEPSEEK_API_KEY";
    }

    syncTabDefaults("sql");
  } catch (err) {
    els.statusBadge.textContent = "⚠ Không kết nối được API :8000";
    renderPaneError("ung", `Lỗi khởi tạo: ${err.message}. Hãy chạy backend bằng scripts/p6/start_demo.ps1.`);
    renderPaneError("grd", `Lỗi khởi tạo: ${err.message}`);
  }
}

bootstrap();
