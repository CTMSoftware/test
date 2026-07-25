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

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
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
    const collapsed = check.status === "ok";
    const fragment = template.content.cloneNode(true);
    const card = fragment.querySelector(".card");
    card.dataset.id = check.id;
    card.classList.add(check.status);
    card.classList.toggle("collapsed", collapsed);
    fragment.querySelector("h2").textContent = check.name;
    fragment.querySelector(".topic").textContent = check.topic ? `Proyecto: ${check.topic}` : "Sin proyecto";
    fragment.querySelector(".description").textContent = check.description || "Sin descripcion";
    fragment.querySelector(".project-meta").innerHTML = renderProjectMeta(check);
    fragment.querySelector(".env-links").innerHTML = renderAccessLinks(check);
    fragment.querySelector(".weekly-context").innerHTML = renderWeeklyContext(check);
    fragment.querySelector(".badge").textContent = statusLabels[check.status] || check.status;
    fragment.querySelector(".rows").innerHTML = check.results.map(renderResult).join("");
    const toggle = fragment.querySelector(".toggle-card");
    setCardToggleLabel(toggle, collapsed);
    toggle.addEventListener("click", () => toggleCard(check.id));
    fragment.querySelector(".run-one").addEventListener("click", () => runOne(check.id));
    fragment.querySelector(".request-report").addEventListener("click", () => toggleReportPanel(check.id));
    fragment.querySelector(".report-panel").addEventListener("submit", (event) => requestCardReport(event, check.id));
    fragment.querySelector(".report-cancel").addEventListener("click", () => closeReportPanel(check.id));
    fragment.querySelector(".context-panel").addEventListener("submit", (event) => requestWeeklyContext(event, check.id, "instructions"));
    fragment.querySelector(".context-now").addEventListener("click", () => requestWeeklyContextNow(check.id));
    fragment.querySelector(".context-cancel").addEventListener("click", () => closeContextPanel(check.id));
    fragment.querySelector(".context-instructions")?.addEventListener("click", () => toggleContextPanel(check.id));
    fragment.querySelectorAll("[data-dependency]").forEach((button) => {
      button.addEventListener("click", () => openDependencyDetail(check.id, button.dataset.dependency));
    });
    root.appendChild(fragment);
  }
}

function toggleCard(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const toggle = card?.querySelector(".toggle-card");
  if (!card || !toggle) return;
  const collapsed = !card.classList.contains("collapsed");
  card.classList.toggle("collapsed", collapsed);
  setCardToggleLabel(toggle, collapsed);
}

function setCardToggleLabel(button, collapsed) {
  if (!button) return;
  button.textContent = collapsed ? "Desplegar" : "Plegar";
  button.setAttribute("aria-expanded", String(!collapsed));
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

function toggleReportPanel(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const panel = card?.querySelector(".report-panel");
  const textarea = card?.querySelector(".report-request");
  if (!panel || !textarea) return;
  panel.hidden = !panel.hidden;
  if (!panel.hidden) textarea.focus();
}

function closeReportPanel(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const panel = card?.querySelector(".report-panel");
  const textarea = card?.querySelector(".report-request");
  if (!panel || !textarea) return;
  panel.hidden = true;
  textarea.value = "";
}

function toggleContextPanel(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const panel = card?.querySelector(".context-panel");
  const textarea = card?.querySelector(".context-request");
  if (!panel || !textarea) return;
  panel.hidden = !panel.hidden;
  if (!panel.hidden) textarea.focus();
}

function closeContextPanel(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const panel = card?.querySelector(".context-panel");
  const textarea = card?.querySelector(".context-request");
  if (!panel || !textarea) return;
  panel.hidden = true;
  textarea.value = "";
}

async function requestWeeklyContextNow(id) {
  const card = document.querySelector(`[data-id="${id}"]`);
  const button = card?.querySelector(".context-now");
  if (button) button.disabled = true;
  try {
    const data = await postJson("api/context-request", { id, mode: "now" });
    window.alert(data.delivered
      ? "Solicitud enviada. El contexto llegara por Telegram."
      : "Solicitud registrada. Queda pendiente de procesar por el agente.");
    closeContextPanel(id);
  } catch (error) {
    window.alert(error.message || "No se ha podido solicitar el contexto.");
  } finally {
    if (button) button.disabled = false;
  }
}

async function requestWeeklyContext(event, id, mode) {
  event.preventDefault();
  const card = document.querySelector(`[data-id="${id}"]`);
  const textarea = card?.querySelector(".context-request");
  const request = textarea?.value.trim() || "";
  if (request.length < 10) {
    textarea?.focus();
    return;
  }
  const submit = card?.querySelector(".context-submit");
  if (submit) submit.disabled = true;
  try {
    const data = await postJson("api/context-request", { id, mode, request });
    window.alert(data.delivered
      ? "Instrucciones enviadas. La respuesta llegara por Telegram."
      : "Instrucciones registradas. Quedan pendientes de procesar por el agente.");
    closeContextPanel(id);
  } catch (error) {
    window.alert(error.message || "No se han podido enviar las instrucciones.");
  } finally {
    if (submit) submit.disabled = false;
  }
}

async function requestCardReport(event, id) {
  event.preventDefault();
  const card = document.querySelector(`[data-id="${id}"]`);
  const textarea = card?.querySelector(".report-request");
  const request = textarea?.value.trim() || "";
  if (request.length < 10) {
    textarea?.focus();
    return;
  }
  const button = card?.querySelector(".request-report");
  const submit = card?.querySelector(".report-submit");
  if (button) {
    button.disabled = true;
    button.textContent = "Solicitando...";
  }
  if (submit) submit.disabled = true;
  try {
    const data = await postJson("api/card-report", { id, request });
    window.alert(data.delivered
      ? "Solicitud enviada. El informe llegara por Telegram."
      : "Solicitud registrada. Queda pendiente de procesar por el agente.");
    closeReportPanel(id);
  } catch (error) {
    window.alert(error.message || "No se ha podido crear la solicitud.");
  } finally {
    if (button) {
      button.disabled = false;
      button.textContent = "Reportar incidencia";
    }
    if (submit) submit.disabled = false;
  }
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

function openDependencyDetail(currentId, dependencyId) {
  const current = findCheck(currentId);
  const dependency = findCheck(dependencyId);
  state.activeDetail = `dependency:${currentId}:${dependencyId}`;
  clearDetailTimer();
  document.getElementById("detailPanel").hidden = false;
  document.getElementById("detailTitle").textContent = "Dependencia de proyecto";
  document.getElementById("detailMeta").textContent = current && dependency
    ? `${current.name} depende de ${dependency.name}`
    : "Relacion de dependencia";
  const checks = [current, dependency].filter(Boolean);
  document.getElementById("detailBody").innerHTML = checks.length
    ? `<div class="detail-list">${checks.map(renderCheckSummary).join("")}</div>`
    : `<p>No hay datos para esta dependencia.</p>`;
  document.getElementById("detailPanel").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderDiskDetail(data) {
  const usage = data.usage || {};
  const projects = (data.projects || []).map(renderProjectDiskBlock).join("");
  const systemRows = renderFileRows(data.system?.files || []);
  const trash = data.trash || {};
  const trashRows = (trash.entries || []).map((entry) => `
    <tr><td>${escapeHtml(entry.name)}</td><td>${escapeHtml(entry.path)}</td><td class="num">${formatGb(entry.gb)}</td></tr>
  `).join("");
  return `
    <p><strong>${usage.used_percent ?? "-"}%</strong> usado · ${usage.used_gb ?? "-"} GB usados / ${usage.free_gb ?? "-"} GB libres</p>
    <section class="disk-section">
      <h3>Proyectos</h3>
      ${projects || `<p>Sin datos de proyectos.</p>`}
    </section>
    <section class="disk-section">
      <h3>Sistema</h3>
      <p>Archivos grandes fuera de los proyectos monitorizados.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Archivo</th><th>Ruta</th><th>Tamano</th></tr></thead>
          <tbody>${systemRows || `<tr><td colspan="3">Sin datos.</td></tr>`}</tbody>
        </table>
      </div>
    </section>
    <section class="disk-section">
      <h3>Papelera</h3>
      <p><strong>${formatGb(trash.gb)}</strong> en papelera.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Origen</th><th>Ruta</th><th>Tamano</th></tr></thead>
          <tbody>${trashRows || `<tr><td colspan="3">Papelera vacia o no encontrada.</td></tr>`}</tbody>
        </table>
      </div>
    </section>
  `;
}

function renderProjectDiskBlock(project) {
  const pathRows = (project.paths || []).map((item) => `
    <tr>
      <td>${escapeHtml(item.name)}</td>
      <td>${escapeHtml(item.path)}</td>
      <td class="num">${formatGb(item.gb)}</td>
    </tr>
    ${renderDatabaseRows(item.databases || [])}
  `).join("");
  return `
    <article class="disk-project">
      <div class="disk-project-head">
        <strong>${escapeHtml(project.name)}</strong>
        <span>${formatGb(project.gb)}</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Bloque</th><th>Ruta / BBDD detectada</th><th>Tamano</th></tr></thead>
          <tbody>${pathRows}</tbody>
        </table>
      </div>
    </article>
  `;
}

function renderDatabaseRows(files) {
  return files.map((file) => `
    <tr class="subrow">
      <td>BBDD</td>
      <td>${escapeHtml(file.path)}</td>
      <td class="num">${formatGb(file.gb)}</td>
    </tr>
  `).join("");
}

function renderFileRows(files) {
  return files.map((file) => `
    <tr>
      <td>${escapeHtml(file.name)}</td>
      <td>${escapeHtml(file.path)}</td>
      <td class="num">${formatGb(file.gb)}</td>
    </tr>
  `).join("");
}

function renderAccessLinks(check) {
  const environments = check.environments || [];
  const links = environments.map((env) => `
    <a href="${escapeAttribute(env.url)}" target="_blank" rel="noopener noreferrer">
      <strong>${escapeHtml(env.name)}</strong>
      <span>${escapeHtml(env.version || "")}</span>
    </a>
  `);
  if (check.repository) {
    links.push(`
      <a class="repo-link" href="${escapeAttribute(check.repository)}" target="_blank" rel="noopener noreferrer">
        <strong>GitHub</strong>
        <span>repositorio asociado</span>
      </a>
    `);
  }
  if (!links.length) return `<p class="env-empty">Pendiente de registrar acceso DEV/PROD/GitHub.</p>`;
  const note = check.external_link_only
    ? `<p class="access-note">Proyecto especial: acceso directo al repositorio GitHub.</p>`
    : "";
  return `${links.join("")}${note}`;
}

function renderProjectMeta(check) {
  const version = `<span>Version: ${escapeHtml(check.version || "sin version registrada")}</span>`;
  const repository = check.repository ? "GitHub registrado" : "GitHub pendiente";
  const disk = check.disk_usage && Number(check.disk_usage.bytes) > 0
    ? ` · Ocupacion: ${formatGb(check.disk_usage.gb)}`
    : "";
  const dependencies = renderDependencies(check);
  return `${version} · ${repository}${disk}${dependencies}`;
}

function renderDependencies(check) {
  const dependencies = check.depends_on || [];
  if (!dependencies.length) return "";
  const buttons = dependencies.map((dependency) => `
    <button class="dependency-link" type="button" data-dependency="${escapeAttribute(dependency.id)}">
      Depende de: ${escapeHtml(dependency.name || dependency.id)}
    </button>
  `).join("");
  return `<span class="dependencies">${buttons}</span>`;
}

function findCheck(id) {
  return state.checks.find((check) => check.id === id);
}

function formatGb(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "-";
  if (number > 0 && number < 0.01) return "<0.01 GB";
  return `${number.toFixed(2)} GB`;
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

function renderWeeklyContext(check) {
  const context = check.weekly_context || {};
  const lines = Array.isArray(context.lines) ? context.lines : [];
  const status = context.status ? `<p><strong>${escapeHtml(context.status)}</strong></p>` : "";
  const usage = context.usage ? `<p>${escapeHtml(context.usage)}</p>` : "";
  const measured = context.measured_at ? `<p>Medicion: ${escapeHtml(context.measured_at)} Europe/Madrid</p>` : "";
  const body = context.available
    ? `${usage}${status}${lines.map((line) => `<p>${escapeHtml(line)}</p>`).join("")}${measured}`
    : `<p>${escapeHtml(context.reason || "Sin contexto semanal registrado.")}</p>`;
  return `
    <div class="weekly-context-box">
      <div class="weekly-context-head">
        <strong>${escapeHtml(context.title || "Contexto semanal")}</strong>
        <button type="button" class="context-instructions">Instrucciones</button>
      </div>
      ${body}
    </div>
  `;
}

function renderResult(result) {
  const diagnostic = renderDiagnostic(result);
  return `
    <div class="row ${result.status}">
      <span class="dot"></span>
      <div>
        <strong>${escapeHtml(result.name)}</strong>
        <small>${escapeHtml(result.kind)} · ${escapeHtml(result.detail || "")}</small>
        ${diagnostic}
      </div>
    </div>
  `;
}

function renderDiagnostic(result) {
  if (result.status === "ok") return "";
  const reason = diagnosticReason(result);
  const action = diagnosticAction(result);
  return `
    <p class="diagnostic">
      <strong>Motivo probable:</strong> ${escapeHtml(reason)}
      <span><strong>Accion:</strong> ${escapeHtml(action)}</span>
    </p>
  `;
}

function diagnosticReason(result) {
  const detail = String(result.detail || "").trim();
  if (result.kind === "service") return `el servicio esta en estado ${detail || "no activo"}.`;
  if (result.kind === "git") return detail.includes("cambio")
    ? "hay cambios locales pendientes de revisar o versionar."
    : `Git ha devuelto: ${detail || "estado no limpio"}.`;
  if (result.kind === "url") return detail
    ? `la URL responde con ${detail}, fuera del rango esperado.`
    : "la URL no responde correctamente.";
  if (result.kind === "port") return detail
    ? `el puerto monitorizado no esta disponible: ${detail}.`
    : "el puerto monitorizado no esta abierto.";
  if (result.kind === "path") return "la ruta esperada no existe en el servidor.";
  return detail || "la comprobacion no esta en estado OK.";
}

function diagnosticAction(result) {
  if (result.kind === "git") return "Reporta la incidencia para revisar los cambios antes de publicar o limpiar.";
  if (result.kind === "service") return "Reporta la incidencia para revisar logs y decidir si reiniciar el servicio.";
  if (result.kind === "url" || result.kind === "port") return "Reporta la incidencia para comprobar conectividad, servicio y logs.";
  if (result.kind === "path") return "Reporta la incidencia para localizar el despliegue o restaurar la ruta.";
  return "Reporta la incidencia para buscar causa y solucion.";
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

function escapeAttribute(value) {
  return escapeHtml(value).replaceAll("'", "&#039;");
}
