const state = {
  checks: [],
  activeDetail: null,
  detailTimer: null,
};

const statusLabels = {
  ok: "OK",
  warn: "Aviso",
  down: "Error",
};

document.getElementById("refreshAll").addEventListener("click", loadAll);
document.getElementById("detailClose").addEventListener("click", closeDetail);
document.getElementById("detailRefresh").addEventListener("click", () => {
  if (state.activeDetail) openDetail(state.activeDetail, { keepTimer: true });
});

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
  const diskLine = disk.used_percent == null
    ? "-"
    : `${disk.used_percent}% · ${disk.used_gb ?? "-"} GB usados / ${disk.free_gb ?? "-"} GB libres`;
  root.innerHTML = `
    <button class="metric" type="button" data-detail="disk"><strong>${diskLine}</strong><span>Disco usado</span></button>
    <button class="metric" type="button" data-detail="memory"><strong>${memory.used_percent ?? "-"}%</strong><span>Memoria usada</span></button>
    <button class="metric" type="button" data-detail="load"><strong>${formatLoad(load)}</strong><span>Carga</span></button>
    <button class="metric" type="button" data-detail="disk"><strong>${disk.free_gb ?? "-"} GB</strong><span>Disco libre</span></button>
  `;
  root.querySelectorAll("[data-detail]").forEach((button) => {
    button.addEventListener("click", () => openDetail(button.dataset.detail));
  });
}

function renderSummary(summary) {
  document.getElementById("summary").innerHTML = `
    <button class="pill ok" type="button" data-filter="ok">${summary.ok || 0} OK</button>
    <button class="pill warn" type="button" data-filter="warn">${summary.warn || 0} avisos</button>
    <button class="pill down" type="button" data-filter="down">${summary.down || 0} errores</button>
  `;
  document.getElementById("summary").querySelectorAll("[data-filter]").forEach((button) => {
    button.addEventListener("click", () => openStatusFilter(button.dataset.filter));
  });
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

async function openDetail(type, options = {}) {
  state.activeDetail = type;
  if (!options.keepTimer) clearDetailTimer();
  const panel = document.getElementById("detailPanel");
  const title = document.getElementById("detailTitle");
  const meta = document.getElementById("detailMeta");
  const body = document.getElementById("detailBody");
  panel.hidden = false;
  body.innerHTML = `<p>Cargando...</p>`;

  if (type === "disk") {
    title.textContent = "Detalle de disco";
    meta.textContent = "Carpetas que mas ocupan dentro del workspace";
    const data = await fetchJson("api/server/disk");
    body.innerHTML = renderDiskDetail(data);
  } else if (type === "memory") {
    title.textContent = "Detalle de memoria";
    meta.textContent = "Top 5 procesos por memoria. Auto-actualiza cada 15 segundos.";
    const data = await fetchJson("api/server/memory");
    body.innerHTML = renderMemoryDetail(data);
    if (!state.detailTimer) {
      state.detailTimer = window.setInterval(() => {
        if (state.activeDetail === "memory") openDetail("memory", { keepTimer: true });
      }, 15000);
    }
  } else if (type === "load") {
    title.textContent = "Que es la carga";
    meta.textContent = "Media del sistema a 1, 5 y 15 minutos";
    const data = await fetchJson("api/server/load");
    body.innerHTML = renderLoadDetail(data);
  }
  panel.scrollIntoView({ behavior: "smooth", block: "start" });
}

function closeDetail() {
  document.getElementById("detailPanel").hidden = true;
  state.activeDetail = null;
  clearDetailTimer();
}

function clearDetailTimer() {
  if (state.detailTimer) window.clearInterval(state.detailTimer);
  state.detailTimer = null;
}

function openStatusFilter(status) {
  const labels = { ok: "OK", warn: "avisos", down: "errores" };
  state.activeDetail = `status:${status}`;
  clearDetailTimer();
  document.getElementById("detailPanel").hidden = false;
  document.getElementById("detailTitle").textContent = `Checks con ${labels[status] || status}`;
  document.getElementById("detailMeta").textContent = "Filtro por estado actual";
  const checks = state.checks.filter((check) => check.status === status);
  document.getElementById("detailBody").innerHTML = checks.length
    ? `<div class="detail-list">${checks.map(renderCheckSummary).join("")}</div>`
    : `<p>No hay elementos con este estado.</p>`;
  document.getElementById("detailPanel").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderDiskDetail(data) {
  const usage = data.usage || {};
  const rows = (data.folders || []).map((folder) => `
    <tr>
      <td>${escapeHtml(folder.name)}</td>
      <td>${escapeHtml(folder.path)}</td>
      <td class="num">${folder.gb} GB</td>
    </tr>
  `).join("");
  return `
    <p><strong>${usage.used_percent ?? "-"}%</strong> usado · ${usage.used_gb ?? "-"} GB usados / ${usage.free_gb ?? "-"} GB libres</p>
    <div class="table-wrap">
      <table>
        <thead><tr><th>Carpeta</th><th>Ruta</th><th>Tamano</th></tr></thead>
        <tbody>${rows || `<tr><td colspan="3">Sin datos.</td></tr>`}</tbody>
      </table>
    </div>
    ${data.error ? `<p class="error">${escapeHtml(data.error)}</p>` : ""}
  `;
}

function renderMemoryDetail(data) {
  const memory = data.memory || {};
  const rows = (data.processes || []).map((process) => `
    <tr>
      <td>${escapeHtml(process.pid)}</td>
      <td>${escapeHtml(process.command)}</td>
      <td class="num">${process.rss_mb} MB</td>
      <td class="num">${process.mem_percent}%</td>
      <td>${escapeHtml(process.args)}</td>
    </tr>
  `).join("");
  return `
    <p><strong>${memory.used_percent ?? "-"}%</strong> usado · ${memory.used_mb ?? "-"} MB usados / ${memory.available_mb ?? "-"} MB libres</p>
    <div class="table-wrap">
      <table>
        <thead><tr><th>PID</th><th>Proceso</th><th>RSS</th><th>%</th><th>Comando</th></tr></thead>
        <tbody>${rows || `<tr><td colspan="5">Sin datos.</td></tr>`}</tbody>
      </table>
    </div>
    ${data.error ? `<p class="error">${escapeHtml(data.error)}</p>` : ""}
  `;
}

function renderLoadDetail(data) {
  return `
    <p>${escapeHtml(data.explanation || "")}</p>
    <p><strong>${formatLoad(data.load)}</strong> con ${data.cpus || "-"} CPU disponibles.</p>
    <p>Como regla rapida: si la carga de 1 minuto supera de forma sostenida el numero de CPU, el servidor puede estar saturado o esperando disco/red.</p>
  `;
}

function renderCheckSummary(check) {
  return `
    <article class="filter-card ${check.status}">
      <strong>${escapeHtml(check.name)}</strong>
      <span>${escapeHtml(statusLabels[check.status] || check.status)}</span>
      <div>${check.results.map(renderResult).join("")}</div>
    </article>
  `;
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
