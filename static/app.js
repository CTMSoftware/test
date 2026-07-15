const state = {
  checks: [],
};

const statusLabels = {
  ok: "OK",
  warn: "Aviso",
  down: "Error",
};

document.getElementById("refreshAll").addEventListener("click", loadAll);

loadAll();
loadVersion();

async function loadVersion() {
  try {
    const version = await fetchJson("api/version");
    const badge = document.getElementById("envVersion");
    if (!badge) return;
    badge.textContent = `${version.environment === "production" ? "ver." : "DEV ver."}${version.version}`;
    badge.classList.toggle("dev", version.environment !== "production");
  } catch {
    // Version badge is informational; the checks panel should still load.
  }
}

async function loadAll() {
  setBusy(true);
  try {
    const data = await fetchJson("api/status");
    state.checks = data.checks;
    render(data);
  } finally {
    setBusy(false);
  }
}

async function runOne(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  card?.classList.add("loading");
  try {
    const result = await fetchJson(`api/check/${encodeURIComponent(id)}`);
    const index = state.checks.findIndex((check) => check.id === id);
    if (index >= 0) state.checks[index] = result;
    render({ checks: state.checks, generated_at: new Date().toISOString(), server: null, summary: summarize(state.checks) });
  } finally {
    card?.classList.remove("loading");
  }
}

async function fetchJson(url) {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function render(data) {
  document.getElementById("updated").textContent = `Ultima comprobacion: ${formatDate(data.generated_at)}`;
  renderMetrics(data.server);
  renderSummary(data.summary || summarize(data.checks));
  renderChecks(data.checks);
}

function renderMetrics(server) {
  const root = document.getElementById("metrics");
  if (!server) return;
  const disk = server.disk || {};
  const memory = server.memory || {};
  const load = server.load || [];
  root.innerHTML = `
    <div class="metric"><strong>${disk.used_percent ?? "-"}%</strong><span>Disco usado</span></div>
    <div class="metric"><strong>${memory.used_percent ?? "-"}%</strong><span>Memoria usada</span></div>
    <div class="metric"><strong>${formatLoad(load)}</strong><span>Carga</span></div>
    <div class="metric"><strong>${disk.free_gb ?? "-"} GB</strong><span>Disco libre</span></div>
  `;
}

function renderSummary(summary) {
  document.getElementById("summary").innerHTML = `
    <div class="pill ok">${summary.ok || 0} OK</div>
    <div class="pill warn">${summary.warn || 0} avisos</div>
    <div class="pill down">${summary.down || 0} errores</div>
  `;
}

function renderChecks(checks) {
  const root = document.getElementById("checks");
  const template = document.getElementById("check-template");
  root.innerHTML = "";
  for (const check of checks) {
    const fragment = template.content.cloneNode(true);
    const card = fragment.querySelector(".card");
    card.dataset.id = check.id;
    card.classList.add(check.status);
    fragment.querySelector("h2").textContent = check.name;
    fragment.querySelector(".topic").textContent = check.topic ? `Tema: ${check.topic}` : "Sin tema";
    fragment.querySelector(".badge").textContent = statusLabels[check.status] || check.status;
    fragment.querySelector(".rows").innerHTML = check.results.map(renderResult).join("");
    fragment.querySelector(".run-one").addEventListener("click", () => runOne(check.id));
    root.appendChild(fragment);
  }
}

function renderResult(result) {
  return `
    <div class="row ${result.status}">
      <span class="dot"></span>
      <div>
        <strong>${escapeHtml(result.name)}</strong>
        <small>${escapeHtml(result.kind)} · ${escapeHtml(result.detail || "")}</small>
      </div>
    </div>
  `;
}

function summarize(checks) {
  return checks.reduce((acc, check) => {
    acc[check.status] = (acc[check.status] || 0) + 1;
    return acc;
  }, { ok: 0, warn: 0, down: 0 });
}

function setBusy(busy) {
  document.getElementById("refreshAll").disabled = busy;
  document.body.classList.toggle("busy", busy);
}

function formatDate(value) {
  if (!value) return "-";
  return new Date(value).toLocaleString("es-ES", { hour12: false });
}

function formatLoad(load) {
  if (!Array.isArray(load) || !load.length) return "-";
  return load.map((item) => Number(item).toFixed(2)).join(" / ");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
