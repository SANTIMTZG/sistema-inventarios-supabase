// Gradio's HTML component owns this interface; no frontend framework is loaded.
const host = element.querySelector(".figma-host");
const root = host.shadowRoot || host.attachShadow({ mode: "open" });
root.replaceChildren();
const style = document.createElement("style");
style.textContent = inventoryStyles;
root.append(style);
const view = document.createElement("div");
root.append(view);
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
const icon = (name, size = 17) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${{ search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/>', grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>', box: '<path d="m12 3 9 5-9 5-9-5 9-5Z M3 8v9l9 5 9-5V8 M12 13v9"/>', swap: '<path d="M4 7h16m-4-4 4 4-4 4M20 17H4m4-4-4 4 4 4"/>', file: '<path d="M6 3h8l4 4v14H6z M14 3v5h5 M9 12h6 M9 16h6"/>', chart: '<path d="M4 4v16h16 M8 16v-5 M13 16V7 M18 16v-8"/>', users: '<circle cx="9" cy="8" r="3"/><path d="M3 20v-3c0-4 12-4 12 0v3 M16 5a3 3 0 0 1 0 6m2 3c2 0 3 1 3 3v3"/>', settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>', plus: '<path d="M12 5v14M5 12h14"/>', bell: '<path d="M18 8a6 6 0 0 0-12 0c0 6-3 7-3 9h18c0-2-3-3-3-9M10 21h4"/>', tag: '<path d="M3 3h8l10 10-8 8L3 11Z"/><circle cx="7.5" cy="7.5" r="1"/>' }[name] || ""}</svg>`;
const roles = {
  Administrador: [
    "Panel administrativo",
    [
      ["Resumen", "grid"],
      ["Inventario", "box"],
      ["Movimientos", "swap"],
      ["Catálogos", "tag"],
      ["Transacciones", "swap"],
      ["Reportes", "chart"],
      ["Usuarios", "users"],
      ["Auditoría", "file"],
    ],
  ],
  Trabajador: [
    "Operación de almacén",
    [
      ["Mi jornada", "grid"],
      ["Solicitudes", "file"],
      ["Entradas", "box"],
      ["Salidas", "swap"],
      ["Transferencias", "swap"],
      ["Existencias", "chart"],
      ["Incidencias", "file"],
    ],
  ],
  Cliente: [
    "Portal de cliente",
    [
      ["Mi resumen", "grid"],
      ["Productos", "box"],
      ["Solicitudes", "file"],
      ["Historial", "chart"],
      ["Mi perfil", "users"],
    ],
  ],
};
const actions = {
  Resumen: "Nuevo movimiento",
  "Mi jornada": "Registrar entrada",
  "Mi resumen": "Nueva solicitud",
  Inventario: "Nuevo producto",
  Movimientos: "Registrar movimiento",
  Catálogos: "Nuevo registro",
  Transacciones: "Nueva transacción",
  Reportes: "Exportar reporte",
  Usuarios: "Nuevo usuario",
  Auditoría: "Exportar bitácora",
  Entradas: "Registrar entrada",
  Salidas: "Registrar salida",
  Transferencias: "Nueva transferencia",
  Existencias: "Registrar entrada",
  Incidencias: "Nueva incidencia",
  Productos: "Nueva solicitud",
  Solicitudes: "Nueva solicitud",
  Historial: "Exportar historial",
  "Mi perfil": "Editar perfil",
  Configuración: "Aplicar cambios",
};
const descriptions = {
  Inventario: "Consulta y administra las existencias de tus productos.",
  Movimientos: "Registra y consulta las operaciones de inventario.",
  Catálogos: "Gestiona la información maestra utilizada en todos los procesos.",
  Transacciones: "Administra solicitudes, aprobaciones y entregas de materiales.",
  Reportes: "Consulta y exporta información de inventario.",
  Usuarios: "Administra las cuentas y permisos del sistema.",
  Auditoría: "Consulta la actividad registrada en el sistema.",
  Solicitudes: "Consulta el estado y detalle de tus solicitudes.",
  Entradas: "Registra las recepciones de materiales.",
  Salidas: "Registra las entregas de materiales.",
  Transferencias: "Gestiona el movimiento entre almacenes.",
  Existencias: "Consulta la disponibilidad de los productos.",
  Incidencias: "Registra y consulta incidencias operativas.",
  Productos: "Explora los productos disponibles.",
  Historial: "Consulta tus solicitudes anteriores.",
  "Mi perfil": "Consulta y actualiza tu información.",
  Configuración: "Personaliza la experiencia y las preferencias de tu cuenta.",
};
const state = {
  user: null,
  page: "",
  catalog: "categories",
  settings: "General",
  report: "valuation",
  rows: [],
  headers: [],
  seq: 0,
  query: "",
  date: "",
  message: "",
  error: "",
  data: null,
};
async function api(path, method = "GET", body) {
  const options = { method, credentials: "same-origin" };
  if (body !== undefined) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }
  const res = await fetch("/api" + path, options);
  if (!res.ok) {
    let msg = "No fue posible completar la operación.";
    try {
      const d = await res.json();
      msg = typeof d.detail === "string" ? d.detail : JSON.stringify(d.detail);
    } catch {}
    throw new Error(msg);
  }
  return res.status === 204 ? null : res.json();
}
const money = (n) =>
  Number(n || 0).toLocaleString("es-MX", {
    style: "currency",
    currency: "MXN",
    maximumFractionDigits: 0,
  });
const num = (n) => Number(n || 0).toLocaleString("es-MX");
const formatDate = (s) =>
  s
    ? new Date(s).toLocaleString("es-MX", {
        timeZone: state.preferences?.timezone || "America/Mexico_City",
      })
    : "—";
const isHome = () => roles[state.user.role][1][0][0] === state.page;
const action = () =>
  state.page === "Solicitudes" && state.user.role === "Trabajador"
    ? "Atender siguiente"
    : actions[state.page];
const pageTitles = {
  Existencias: "Consulta de existencias",
  Productos: "Catálogo de productos",
  Catálogos: "Administración de catálogos",
  Transacciones: "Administración de transacciones",
  Reportes: "Consultas y reportes",
  Usuarios: "Usuarios y permisos",
  Solicitudes: "Mis solicitudes",
  Historial: "Historial de solicitudes",
};
const pageEyebrows = {
  Inventario: "GESTIÓN DE INVENTARIO",
  Movimientos: "GESTIÓN DE INVENTARIO",
  Catálogos: "GESTIÓN DE INVENTARIO",
  Transacciones: "CONTROL DE CONSISTENCIA",
  Reportes: "ANÁLISIS EMPRESARIAL",
  Usuarios: "GESTIÓN DE ACCESOS",
  Auditoría: "SEGURIDAD Y CONTROL",
  Productos: "CATÁLOGO DISPONIBLE",
  Configuración: "PREFERENCIAS DEL SISTEMA",
};
const title = () =>
  state.page === "Solicitudes" && state.user.role === "Trabajador"
    ? "Solicitudes por atender"
    : pageTitles[state.page] || state.page;
const msg = () =>
  `<div id="feedback" role="status">${state.error ? `<p class="native-error">${esc(state.error)}</p>` : state.message ? `<p class="native-success">${esc(state.message)}</p>` : ""}</div>`;
function loginScreen(error = "") {
  view.innerHTML = `<div class="login-page"><section class="login-art"><div class="login-logo"><span>A</span> ALMACÉN</div><div class="login-message"><p>INVENTARIO MULTI-ALMACÉN</p><h1>Control claro.<br>Decisiones precisas.</h1><span>Gestiona existencias, movimientos y reportes desde una plataforma diseñada para tu operación.</span></div><div class="orb orb-one"></div><div class="orb orb-two"></div><div class="login-proof"><strong>3</strong><span>Perfiles para una operación conectada</span></div></section><section class="login-panel"><form id="login"><p class="login-kicker">BIENVENIDO A ALMACÉN</p><h2>Iniciar sesión</h2><span class="login-subtitle">Ingresa tus credenciales para continuar.</span>${error ? `<p class="native-error" role="alert">${esc(error)}</p>` : ""}<label>Correo electrónico<input name="email" type="email" required autocomplete="username" placeholder="correo@almacen.com"></label><label>Contraseña<input name="password" type="password" required autocomplete="current-password" placeholder="Tu contraseña"></label><div class="login-options"></div><button class="login-submit" type="submit">Iniciar sesión</button></form></section></div>`;
  view.querySelector("#login").onsubmit = async (e) => {
    e.preventDefault();
    const button = e.target.querySelector("button");
    button.disabled = true;
    try {
      state.user = await api("/auth/login", "POST", Object.fromEntries(new FormData(e.target)));
      state.preferences = {};
      await navigate(roles[state.user.role][1][0][0]);
    } catch (err) {
      loginScreen(err.message);
    }
  };
}
function shell() {
  const [eyebrow, menu] = roles[state.user.role];
  const initials = state.user.name
    .split(" ")
    .map((x) => x[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
  view.innerHTML = `<div class="app-shell"><aside class="sidebar"><div class="logo"><span>A</span><div><strong>Almacén</strong><small>Control de inventario</small></div></div><label class="search">${icon("search", 15)}<input id="global-search" aria-label="Buscar" placeholder="Buscar..."><kbd>Ctrl K</kbd></label><p class="nav-title">MENÚ PRINCIPAL</p><nav>${menu.map(([p, i]) => `<button data-page="${esc(p)}" class="${state.page === p ? "active" : ""}">${icon(i)}<span>${esc(p)}</span></button>`).join("")}</nav><div class="sidebar-bottom"><button class="settings" data-page="Configuración">${icon("settings")} Configuración</button><div class="profile"><span>${esc(initials)}</span><div><strong>${esc(state.user.name)}</strong><small>${esc(state.user.role)}</small></div></div><button class="logout-button" id="logout">Cerrar sesión</button></div></aside><main><header class="topbar ${isHome() ? "" : "module-topbar"}">${isHome() ? `<div><p>${esc(eyebrow)}</p><h1>Hola, ${esc(state.user.name.split(" ")[0])}</h1></div>` : `<div class="module-topbar-heading"><p>${esc(pageEyebrows[state.page] || eyebrow.toUpperCase())}</p><h1>${esc(title())}</h1><span>${esc(descriptions[state.page] || "")}</span></div>`}<div class="top-actions"><button class="icon-button" aria-label="Buscar" id="search-button">${icon("search", 18)}</button><button class="icon-button" aria-label="Notificaciones" id="notification-button">${icon("bell", 18)}</button>${action() ? `<button id="page-action" class="create-button">${icon("plus")} ${esc(action())}</button>` : ""}</div></header>${msg()}<div id="module" class="module-page" aria-live="polite"><p class="native-empty">Cargando…</p></div></main></div>`;
  view.querySelectorAll("[data-page]").forEach((b) => (b.onclick = () => navigate(b.dataset.page)));
  view.querySelector("#logout").onclick = async () => {
    try {
      await api("/auth/logout", "POST");
      state.user = null;
      state.preferences = {};
      loginScreen();
    } catch (e) {
      showError(e);
    }
  };
  const search = view.querySelector("#global-search");
  search.value = state.query;
  view.onkeydown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      search.focus();
    }
  };
  search.onkeydown = async (e) => {
    if (e.key === "Enter") {
      const q = search.value;
      await navigate(
        state.user.role === "Administrador"
          ? "Inventario"
          : state.user.role === "Cliente"
            ? "Productos"
            : "Existencias",
        q,
      );
    }
  };
  view.querySelector("#search-button").onclick = () => search.focus();
  view.querySelector("#notification-button").onclick = () => showNotifications().catch(showError);
  const pageAction = view.querySelector("#page-action");
  if (pageAction) pageAction.onclick = () => runAction().catch(showError);
}
function showError(error) {
  state.error = error.message || String(error);
  state.message = "";
  const el = view.querySelector("#feedback");
  if (el) el.innerHTML = `<p class="native-error" role="alert">${esc(state.error)}</p>`;
}
async function showNotifications() {
  const button = view.querySelector("#notification-button");
  const old = view.querySelector(".notification-panel");
  if (old) {
    old.remove();
    return;
  }
  const panel = document.createElement("div");
  panel.className = "notification-panel";
  panel.innerHTML =
    '<header><strong>Notificaciones</strong><button aria-label="Cerrar notificaciones">×</button></header><p class="native-empty">Cargando…</p>';
  button.after(panel);
  panel.querySelector("button").onclick = () => panel.remove();
  try {
    const prefs = (await api("/settings")).preferences || {};
    const notices = [];
    if (prefs.request_updates !== false) {
      const rows = await api("/requests");
      for (const r of rows.slice(0, 5))
        notices.push([r.folio, `${r.status} · ${r.warehouse}`, "blue"]);
    }
    if (state.user.role !== "Cliente" && prefs.stock_alerts !== false) {
      const d = await server.load_summary("dashboard");
      for (const r of (d.low_stock || []).slice(0, 3))
        notices.push([r.name, `${r.quantity} unidades · ${r.warehouse}`, "amber"]);
    }
    panel.querySelector(".native-empty").remove();
    panel.insertAdjacentHTML(
      "beforeend",
      notices
        .map(
          ([title, desc, color]) =>
            `<article><i class="alert-dot ${color}"></i><div><strong>${esc(title)}</strong><p>${esc(desc)}</p></div></article>`,
        )
        .join("") || '<p class="native-empty">No hay avisos disponibles.</p>',
    );
  } catch (e) {
    panel.querySelector(".native-empty").textContent = e.message;
  }
}
const module = () => view.querySelector("#module");
const card = (label, body, sub = "") =>
  `<section class="card"><div class="card-header"><div><p>${esc(sub)}</p><h2>${esc(label)}</h2></div></div>${body}</section>`;
const metric = (label, value, i, note = "Datos actuales") =>
  `<article class="metric"><div class="metric-mark mark-${i}"></div><p>${esc(label)}</p><h2>${esc(value)}</h2><small>${esc(note)}</small></article>`;
const metricGrid = (items) =>
  `<section class="metrics">${items.map(([label, value, note], i) => metric(label, value, i, note)).join("")}</section>`;
const badge = (value) =>
  `<b class="table-status ${/entregada|disponible|aprobada|activo/i.test(value) ? "disponible" : /cancelada|crítico|inactivo/i.test(value) ? "crítico" : "bajo"}">${esc(value)}</b>`;
const bar = (label, value, max) =>
  `<div class="native-bar"><span>${esc(label)}</span><i><b style="width:${Math.min(100, Math.max(0, (Number(value) * 100) / Math.max(1, max)))}%"></b></i><strong>${esc(num(value))}</strong></div>`;
function tableHTML(headers, rows, buttons, tools = true) {
  return `<section class="card table-card">${tools ? `<div class="table-tools"><label>${icon("search", 15)}<input id="table-search" aria-label="Filtrar tabla" placeholder="Buscar..." value="${esc(state.query)}"></label><input id="date-filter" class="native-date" type="date" aria-label="Filtrar por fecha" value="${esc(state.date)}"></div>` : ""}<div class="table-wrap"><table><thead><tr>${headers.map(([label]) => `<th>${esc(label)}</th>`).join("")}${buttons ? "<th>Acciones</th>" : ""}</tr></thead><tbody>${
    rows
      .map(
        (r) =>
          `<tr>${headers
            .map(([, key, kind]) => {
              const v = typeof key === "number" ? r[key] : r[key];
              return `<td>${kind === "date" ? esc(formatDate(v)) : kind === "badge" ? badge(v) : kind === "money" ? esc(money(v)) : esc(v ?? "—")}</td>`;
            })
            .join("")}${
            buttons
              ? `<td><div class="row-actions">${buttons(r)
                  .map(
                    ([a, id]) =>
                      `<button data-row-action="${esc(a)}" data-id="${esc(id)}">${esc(a)}</button>`,
                  )
                  .join("")}</div></td>`
              : ""
          }</tr>`,
      )
      .join("") ||
    `<tr><td colspan="${headers.length + (buttons ? 1 : 0)}" class="native-empty">No hay registros para mostrar.</td></tr>`
  }</tbody></table></div><div class="table-footer"><span>${rows.length} registros</span></div></section>`;
}
function setTable(headers, rows, buttons, tools = true) {
  state.headers = headers;
  state.rows = rows;
  state.buttons = buttons;
  state.tools = tools;
  redrawTable();
}
function redrawTable() {
  const filtered = state.rows.filter(
    (r) =>
      (!state.query ||
        JSON.stringify(r).toLocaleLowerCase().includes(state.query.toLocaleLowerCase())) &&
      (!state.date ||
        Object.values(r).some((v) => typeof v === "string" && v.startsWith(state.date))),
  );
  let spot = module().querySelector("#table-area");
  if (!spot) {
    spot = document.createElement("div");
    spot.id = "table-area";
    module().append(spot);
  }
  spot.innerHTML = tableHTML(state.headers, filtered, state.buttons, state.tools);
  const search = spot.querySelector("#table-search");
  if (search)
    search.oninput = () => {
      state.query = search.value;
      const pos = search.selectionStart;
      const q = state.query;
      const page = state.page;
      redrawTable();
      const next = spot.querySelector("#table-search");
      next.focus();
      next.setSelectionRange(pos, pos);
      if (["Inventario", "Productos", "Existencias"].includes(page)) {
        clearTimeout(state.searchTimer);
        state.searchTimer = setTimeout(async () => {
          try {
            const rows = await server.search_products(q);
            if (state.page === page && state.query === q) {
              state.rows = rows;
              const active = root.activeElement;
              const focused = active?.id === "table-search";
              const caret = active?.selectionStart;
              redrawTable();
              if (focused) {
                const input = spot.querySelector("#table-search");
                input.focus();
                input.setSelectionRange(caret, caret);
              }
            }
          } catch (e) {
            showError(e);
          }
        }, 250);
      }
    };
  const date = spot.querySelector("#date-filter");
  if (date)
    date.onchange = () => {
      state.date = date.value;
      redrawTable();
    };
  spot
    .querySelectorAll("[data-row-action]")
    .forEach(
      (b) => (b.onclick = () => rowAction(b.dataset.rowAction, b.dataset.id).catch(showError)),
    );
}
const fields = {
  product: [
    ["SKU", "sku"],
    ["Producto", "name"],
    ["Categoría", "category"],
    ["Stock", "stock", "number"],
  ],
  movement: [
    ["Tipo", "kind", ["ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"]],
    ["Almacén", "warehouse"],
    ["Almacén destino", "target_warehouse", "optional"],
    ["Producto (SKU)", "product"],
    ["Cantidad", "quantity", "number"],
    ["Notas", "notes", "optional"],
  ],
  catalog: [
    ["Código", "code"],
    ["Nombre", "name"],
    ["Descripción", "details", "optional"],
  ],
  user: [
    ["Nombre", "name"],
    ["Correo", "email", "email"],
    ["Rol", "role", ["Administrador", "Trabajador", "Cliente"]],
    ["Almacén", "warehouse", "optional"],
    ["Contraseña", "password", "password"],
  ],
  incident: [
    ["Tipo de incidencia", "incident_type"],
    ["Prioridad", "priority", ["BAJA", "MEDIA", "ALTA", "URGENTE"]],
    ["Almacén", "warehouse"],
    ["SKU", "sku", "optional"],
    ["Descripción", "description"],
  ],
  profile: [["Nombre", "name"]],
  password: [
    ["Contraseña actual", "current", "password"],
    ["Contraseña nueva", "replacement", "password"],
  ],
};
function field([label, name, type = "text"], value = "") {
  return `<label>${esc(label)}${Array.isArray(type) ? `<select name="${esc(name)}">${type.map((v) => `<option ${v === value ? "selected" : ""}>${esc(v)}</option>`).join("")}</select>` : `<input name="${esc(name)}" type="${type === "optional" ? "text" : esc(type)}" value="${esc(value)}" ${type === "number" ? 'step="any"' : ""} ${type === "optional" ? "" : "required"}>`}</label>`;
}
function form(label, spec, path, method = "POST", defaults = {}, transform = (b) => b) {
  module().querySelector("#operation-form")?.remove();
  const box = document.createElement("form");
  box.id = "operation-form";
  box.className = "card quick-form native-form";
  box.innerHTML = `<h2>${esc(label)}</h2><div>${spec.map((f) => field(f, defaults[f[1]])).join("")}</div><footer><button type="button" data-close>Cancelar</button><button type="submit">Guardar</button></footer>`;
  module().prepend(box);
  box.querySelector("[data-close]").onclick = () => box.remove();
  box.onsubmit = async (e) => {
    e.preventDefault();
    const b = box.querySelector("[type=submit]");
    b.disabled = true;
    try {
      const result = await api(path, method, transform(Object.fromEntries(new FormData(box))));
      if (path === "/procedures" || path === "/transactions/demo") {
        box.querySelector(".demo-result")?.remove();
        const output = document.createElement("p");
        output.className = "demo-result";
        output.textContent = JSON.stringify(result);
        box.append(output);
        b.disabled = false;
        return;
      }
      await navigate(state.page, "", "Cambios guardados.");
    } catch (err) {
      showError(err);
      b.disabled = false;
    }
  };
  box.scrollIntoView({ block: "nearest" });
  return box;
}
function tabs(items, active, select) {
  const nav = document.createElement("div");
  nav.className = "native-tabs";
  nav.innerHTML = items
    .map(
      ([id, label]) =>
        `<button data-tab="${esc(id)}" class="${id === active ? "active" : ""}">${esc(label)}</button>`,
    )
    .join("");
  module().append(nav);
  nav.querySelectorAll("button").forEach((b) => (b.onclick = () => select(b.dataset.tab)));
}
async function renderHome(seq) {
  const role = state.user.role;
  let html = "";
  if (role === "Cliente") {
    const [orders, products] = await Promise.all([
      server.load_summary("requests"),
      server.search_products(""),
    ]);
    const active = orders.filter((r) => !["ENTREGADA", "CANCELADA"].includes(r.status));
    html =
      metricGrid([
        ["Solicitudes activas", active.length],
        ["Productos disponibles", products.filter((p) => p.quantity > 0).length],
        ["Último pedido", orders[0]?.folio || "—"],
        ["Pedidos entregados", orders.filter((r) => r.status === "ENTREGADA").length],
      ]) +
      card(
        "Últimas solicitudes",
        tableHTML(
          [
            ["Folio", "folio"],
            ["Almacén", "warehouse"],
            ["Estado", "status", "badge"],
          ],
          orders.slice(0, 5),
          null,
          false,
        ),
      );
  } else {
    const d = await server.load_summary("dashboard");
    const i = d.indicators;
    let m = [
      ["Valor del inventario", money(i.inventory_value)],
      ["Unidades disponibles", num(i.available_units)],
      ["Movimientos hoy", num(i.movements_today)],
      ["Stock crítico", num(i.low_stock)],
    ];
    if (role === "Trabajador") {
      const r = await api("/requests");
      const movements = await api("/movements");
      m = [
        [
          "Tareas pendientes",
          r.filter((x) => ["APROBADA", "PREPARACION"].includes(x.status)).length,
        ],
        ["Entradas registradas", movements.filter((x) => x.kind === "ENTRADA").length],
        ["Salidas registradas", movements.filter((x) => x.kind === "SALIDA").length],
        ["Transferencias", movements.filter((x) => x.kind === "TRANSFERENCIA").length],
      ];
    }
    const grouped = {};
    for (const item of d.trend || []) {
      const month = item.date.slice(0, 7);
      grouped[month] ??= { ENTRADA: 0, SALIDA: 0 };
      grouped[month][item.kind] = (grouped[month][item.kind] || 0) + Number(item.quantity);
    }
    const months = Object.keys(grouped).sort().slice(-12),
      max = Math.max(1, ...months.flatMap((k) => [grouped[k].ENTRADA, grouped[k].SALIDA]));
    const chart = months.length
      ? `<div class="chart"><svg class="native-chart" viewBox="0 0 600 220" role="img" aria-label="Movimientos mensuales">${[0, 1, 2, 3, 4].map((i) => `<path stroke="#e5e8ed" d="M0 ${20 + i * 40}H600"/>`).join("")}${["ENTRADA", "SALIDA"].map((kind, n) => `<polyline fill="none" stroke="${n ? "#1da66d" : "#2e6bdc"}" stroke-width="3" stroke-linejoin="round" points="${months.map((k, i) => `${20 + (i * 560) / Math.max(1, months.length - 1)},${180 - ((grouped[k][kind] || 0) * 160) / max}`).join(" ")}"/>`).join("")}${months.map((k, i) => `<text x="${20 + (i * 560) / Math.max(1, months.length - 1)}" y="210" fill="#7b8699" font-size="10" text-anchor="middle">${esc(k.slice(5))}</text>`).join("")}</svg></div>`
      : '<p class="native-empty">No hay movimientos registrados.</p>';
    html =
      metricGrid(m) +
      `<section class="main-grid">${card("Movimientos mensuales", chart, "ENTRADAS Y SALIDAS")}${card("Inventario por almacén", (d.warehouses || []).map((x) => bar(x.name, x.units, Math.max(1, ...d.warehouses.map((y) => y.units)))).join(""))}</section><section class="bottom-grid">${card(
        "Stock crítico",
        tableHTML(
          [
            ["Producto", "name"],
            ["Almacén", "warehouse"],
            ["Stock", "quantity"],
            ["Mínimo", "minimum"],
          ],
          d.low_stock || [],
          null,
          false,
        ),
      )}${card(
        "Movimientos recientes",
        tableHTML(
          [
            ["Folio", "folio"],
            ["Tipo", "kind"],
            ["Cantidad", "quantity"],
          ],
          d.recent_movements || [],
          null,
          false,
        ),
      )}</section>`;
  }
  if (seq === state.seq) module().innerHTML = html;
}
async function navigate(page, query = "", message = "") {
  if (!state.user) return;
  const allowed = [...roles[state.user.role][1].map((x) => x[0]), "Configuración"];
  if (!allowed.includes(page)) return;
  clearTimeout(state.searchTimer);
  state.rows = [];
  state.headers = [];
  state.page = page;
  state.query = query;
  state.date = "";
  state.error = "";
  state.message = message;
  const seq = ++state.seq;
  shell();
  try {
    if (isHome()) return await renderHome(seq);
    let rows = [],
      headers = [],
      buttons = null;
    const ready = () => seq === state.seq;
    if (["Inventario", "Productos", "Existencias"].includes(page)) {
      rows = await server.search_products(query);
      headers = [
        ["SKU", "sku"],
        ["Producto", "name"],
        ["Categoría", "category"],
        ["Almacén", "warehouse"],
        ["Stock", "quantity"],
        ["Estado", "status", "badge"],
      ];
      buttons =
        page === "Inventario"
          ? (r) => [
              ["Editar", r.id],
              ["Desactivar", r.id],
            ]
          : page === "Productos"
            ? (r) => [["Solicitar", r.id]]
            : null;
    } else if (["Movimientos", "Entradas", "Salidas", "Transferencias"].includes(page)) {
      rows = await api("/movements");
      const kind = { Entradas: "ENTRADA", Salidas: "SALIDA", Transferencias: "TRANSFERENCIA" }[
        page
      ];
      if (kind) rows = rows.filter((r) => r.kind === kind);
      headers = [
        ["Folio", "folio"],
        ["Tipo", "kind", "badge"],
        ["Concepto", "concept"],
        ["Almacén", "warehouse"],
        ["Cantidad", "quantity"],
        ["Usuario", "owner"],
        ["Fecha", "created_at", "date"],
      ];
    } else if (page === "Catálogos") {
      rows = await api("/catalogs/" + state.catalog);
      headers = [
        ["Código", "code"],
        ["Nombre", "name"],
        ["Descripción", "details"],
        ["Activo", "active"],
        ["Última modificación", "updated_at", "date"],
      ];
      buttons = (r) => [
        ["Editar", r.id],
        [r.active ? "Desactivar" : "Activar", r.id],
      ];
      if (ready()) {
        module().innerHTML = "";
        tabs(
          [
            ["categories", "Categorías"],
            ["warehouses", "Almacenes"],
            ["suppliers", "Proveedores"],
          ],
          state.catalog,
          (k) => {
            state.catalog = k;
            navigate(page);
          },
        );
      }
    } else if (["Transacciones", "Solicitudes", "Historial"].includes(page)) {
      const client = state.user.role === "Cliente";
      if (client) rows = await api("/requests");
      else {
        const [orders, counts] = await Promise.all([
          api("/transactions/requests"),
          api("/transactions/summary"),
        ]);
        rows = orders;
        state.transactionCounts = counts;
      }
      if (page === "Historial")
        rows = rows.filter((r) => ["ENTREGADA", "CANCELADA"].includes(r.status));
      headers = [
        ["Folio", "folio"],
        ["Almacén", "warehouse"],
        ["Estado", "status", "badge"],
        ["Fecha", "created_at", "date"],
      ];
      if (!client) headers.splice(1, 0, ["Solicitante", "requester"], ["Prioridad", "priority"]);
      buttons = (r) => {
        const a = [["Detalle", r.id]];
        if (client && r.status === "ENVIADA") a.push(["Cancelar", r.id]);
        if (state.user.role === "Administrador" && r.status === "ENVIADA")
          a.push(["Editar", r.id], ["Aprobar", r.id], ["Cancelar", r.id]);
        if (!client && r.status === "APROBADA") a.push(["Preparar", r.id], ["Sin stock", r.id]);
        if (!client && r.status === "PREPARACION") a.push(["Entregar", r.id], ["Sin stock", r.id]);
        return a;
      };
      if (ready() && page !== "Historial") {
        module().innerHTML = metricGrid([
          ["Pendientes", rows.filter((r) => r.status === "ENVIADA").length],
          ["Aprobadas", rows.filter((r) => r.status === "APROBADA").length],
          ["En preparación", rows.filter((r) => r.status === "PREPARACION").length],
          ["Entregadas", rows.filter((r) => r.status === "ENTREGADA").length],
        ]);
      }
    } else if (page === "Usuarios") {
      rows = await api("/users");
      headers = [
        ["Nombre", "name"],
        ["Correo", "email"],
        ["Rol", "role"],
        ["Almacén", "warehouse"],
        ["Activo", "active"],
        ["Último acceso", "last_login_at", "date"],
      ];
    } else if (page === "Auditoría") {
      rows = await api("/audit");
      headers = [
        ["Fecha", "date", "date"],
        ["Usuario", "user"],
        ["Acción", "action"],
        ["Entidad", "entity"],
        ["Registro", "entity_id"],
      ];
    } else if (page === "Incidencias") {
      rows = await api("/incidents");
      headers = [
        ["Folio", "folio"],
        ["Tipo", "type"],
        ["Prioridad", "priority", "badge"],
        ["Estado", "status", "badge"],
        ["Almacén", "warehouse"],
        ["Descripción", "description"],
      ];
    } else if (page === "Reportes") {
      if (!ready()) return;
      module().innerHTML = "";
      tabs(
        [
          ["valuation", "Valuación"],
          ["kardex", "Kardex"],
          ["rotation", "Rotación"],
        ],
        state.report,
        (k) => {
          state.report = k;
          navigate(page);
        },
      );
      const f = document.createElement("form");
      f.className = "card quick-form native-form";
      f.innerHTML = `<div>${state.report === "kardex" ? field(["SKU", "sku"]) + field(["Desde", "start", "date"]) + field(["Hasta", "end", "date"]) : state.report === "rotation" ? field(["Días", "days", "number"], 30) : field(["Almacén", "warehouse", "optional"])}</div><footer><button type="submit">Consultar</button></footer>`;
      module().append(f);
      f.onsubmit = async (e) => {
        e.preventDefault();
        try {
          await fetchReport(Object.fromEntries(new FormData(f)));
        } catch (err) {
          showError(err);
        }
      };
      if (state.report === "valuation") await fetchReport({}, seq);
      if (ready()) academicTools();
      return;
    } else if (page === "Mi perfil") {
      const p = await api("/profile");
      if (ready()) {
        module().innerHTML = card(
          "Información personal",
          `<p><strong>${esc(p.name)}</strong></p><p>${esc(p.email)}</p><p>${esc(p.role)}</p>`,
        );
        state.data = p;
      }
      return;
    } else if (page === "Configuración") {
      const data = await api("/settings");
      if (ready()) {
        state.preferences = data.preferences || {};
        renderSettings();
      }
      return;
    }
    if (!ready()) return;
    if (page === "Transacciones" || (page === "Solicitudes" && state.user.role === "Trabajador")) {
      state.rows = rows;
      return renderTransactions(rows);
    }
    module().querySelector(":scope > .native-empty")?.remove();
    if (!module().querySelector(".metrics,.native-tabs")) module().innerHTML = "";
    setTable(headers, rows, buttons, true);
  } catch (err) {
    if (seq === state.seq) {
      module().innerHTML = "";
      showError(err);
    }
  }
}
async function fetchReport(values, seq = state.seq) {
  const query = new URLSearchParams({ kind: state.report, ...values });
  const data = await api("/reports?" + query);
  if (seq !== state.seq || state.page !== "Reportes") return;
  setTable(
    data.headers.map((h, i) => [h, i]),
    data.rows,
    null,
    false,
  );
}
function renderTransactions(rows, selectedId) {
  const admin = state.user.role === "Administrador";
  const active = rows.find((r) => String(r.id) === String(selectedId)) || rows[0];
  const counts = [
    ["Por revisar", state.transactionCounts?.ENVIADA ?? 0, "Solicitudes de clientes", "amber"],
    [
      "Reservadas",
      (state.transactionCounts?.APROBADA ?? 0) + (state.transactionCounts?.PREPARACION ?? 0),
      "Listas para preparar",
      "blue",
    ],
    ["Entregadas", state.transactionCounts?.ENTREGADA ?? 0, "Inventario descontado", "green"],
    ["Canceladas", state.transactionCounts?.CANCELADA ?? 0, "Sin afectación de stock", "red"],
  ];
  module().innerHTML = `<div class="module-page transaction-workspace"><section class="transaction-metrics">${counts.map(([label, n, detail, color]) => `<article><i class="${color}"></i><span>${label}</span><strong>${n}</strong><small>${detail}</small></article>`).join("")}</section><div class="transaction-layout request-transaction-layout"><section class="card transaction-list request-transaction-list"><header class="card-header"><div><p>SOLICITUDES DE CLIENTES</p><h2>Operaciones de inventario</h2></div><button id="refresh-requests">Actualizar</button></header>${rows.map((r) => `<article tabindex="0" role="button" aria-label="Seleccionar ${esc(r.folio)}" data-request="${esc(r.id)}" class="${r === active ? "selected" : ""}"><span class="transaction-pulse ${r.status === "ENVIADA" ? "p-1" : r.status === "CANCELADA" ? "p-2" : ""}"></span><div><strong>${esc(r.folio)}</strong><small>${esc(r.requester)} · ${esc(r.warehouse)}</small></div><div><b>${r.items?.length || 0} partidas</b><small>${esc(num(r.items?.reduce((a, i) => a + Number(i.quantity), 0)))} unidades</small></div><em>${esc(r.status)}</em><span>›</span></article>`).join("") || '<p class="native-empty">Sin solicitudes</p>'}</section><aside class="card request-transaction-detail">${active ? transactionDetail(active, admin) : '<p class="native-empty">Selecciona una solicitud</p>'}</aside></div></div>`;
  module().querySelector("#refresh-requests").onclick = () => navigate(state.page);
  module()
    .querySelectorAll("[data-request]")
    .forEach((el) => {
      const select = () => renderTransactions(rows, el.dataset.request);
      el.onclick = select;
      el.onkeydown = (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          select();
        }
      };
    });
  const edit = module().querySelector("#edit-order");
  if (edit) edit.onclick = () => orderForm(active).catch(showError);
  module()
    .querySelectorAll("[data-decision]")
    .forEach(
      (b) =>
        (b.onclick = async () => {
          const action = b.dataset.decision;
          const reason = module().querySelector("#decision-reason")?.value.trim();
          if (["cancel", "no-stock"].includes(action) && (!reason || reason.length < 3))
            return showError(new Error("Indica un motivo de al menos tres caracteres."));
          b.disabled = true;
          try {
            await api(
              "/transactions/requests/" + active.id + "/" + action,
              "POST",
              ["cancel", "no-stock"].includes(action) ? { reason } : undefined,
            );
            await navigate(state.page, "", "Solicitud actualizada.");
          } catch (err) {
            showError(err);
            b.disabled = false;
          }
        }),
    );
}
function transactionDetail(r, admin) {
  const items = r.items || [];
  const actions = [];
  if (admin && ["ENVIADA", "APROBADA", "PREPARACION"].includes(r.status))
    actions.push(["cancel", "Cancelar solicitud", "transaction-cancel"]);
  if (!admin && ["APROBADA", "PREPARACION"].includes(r.status))
    actions.push(["no-stock", "Reportar sin stock", "transaction-cancel"]);
  if (admin && r.status === "ENVIADA")
    actions.push(["approve", "Aprobar y reservar", "transaction-approve"]);
  if (r.status === "APROBADA")
    actions.push(["process", "Iniciar preparación", "transaction-approve"]);
  if (r.status === "PREPARACION")
    actions.push(["deliver", "Confirmar entrega", "transaction-approve"]);
  return `<header><div><p>DETALLE DE SOLICITUD</p><h2>${esc(r.folio)}</h2></div><div class="transaction-detail-actions">${admin && r.status === "ENVIADA" ? '<button id="edit-order">Editar orden</button>' : ""}${badge(r.status)}</div></header><div class="transaction-customer"><span class="user-avatar">${esc(
    (r.requester || "")
      .split(" ")
      .map((s) => s[0])
      .join("")
      .slice(0, 2),
  )}</span><div><strong>${esc(r.requester)}</strong><small>${esc(r.warehouse)} · Prioridad ${esc(r.priority)}</small></div></div><div class="transaction-items"><div class="transaction-item-head"><span>Producto</span><span>Solicitado</span><span>Disponible</span><span>Importe</span></div>${items.map((i) => `<div class="transaction-item"><div><strong>${esc(i.name)}</strong><small>${esc(i.sku)}</small></div><b>${esc(i.quantity)}</b><b class="${Number(i.available) < Number(i.quantity) && r.status === "ENVIADA" ? "insufficient" : ""}">${esc(i.available ?? "—")}</b><span>${esc(money(Number(i.quantity) * Number(i.unit_cost)))}</span></div>`).join("")}</div>${r.notes ? `<div class="transaction-notes"><strong>Notas del cliente</strong><p>${esc(r.notes)}</p></div>` : ""}<div class="transaction-total"><span>Total estimado</span><strong>${esc(money(items.reduce((a, i) => a + Number(i.quantity) * Number(i.unit_cost), 0)))}</strong></div>${actions.length ? `<div class="transaction-decision"><label>${admin ? "Motivo de rechazo o cancelación" : "Observación de almacén"}<input id="decision-reason" placeholder="Obligatorio para cancelar o reportar faltantes"></label><div>${actions.map(([op, label, cls]) => `<button data-decision="${op}" class="${cls}">${label}</button>`).join("")}</div></div>` : ""}<footer class="transaction-trace"><span>Flujo transaccional</span><b>${r.status === "ENVIADA" ? "Validar → Bloquear → Reservar" : r.status === "APROBADA" ? "Reserva activa → Preparar → Entregar" : r.status === "PREPARACION" ? "Preparación → Entrega" : r.status === "ENTREGADA" ? "COMMIT · inventario actualizado" : "ROLLBACK · reservas liberadas"}</b></footer>`;
}
function academicTools() {
  const el = document.createElement("details");
  el.className = "card";
  el.innerHTML = `<summary>Funciones, procedimientos y prueba de transacciones</summary><div class="native-tabs"><button id="procedure-demo">Ejecutar función o procedimiento</button><button id="isolation-demo">Probar aislamiento</button></div>`;
  module().append(el);
  el.querySelector("#procedure-demo").onclick = () =>
    form(
      "Funciones y procedimientos",
      [
        [
          "Operación",
          "operation",
          [
            "fn_stock_available",
            "fn_inventory_value",
            "fn_product_rotation",
            "sp_transfer_inventory",
            "sp_approve_request",
            "sp_cancel_request",
          ],
        ],
        ["ID producto", "product_id", "optional"],
        ["ID almacén", "warehouse_id", "optional"],
        ["ID destino", "target_id", "optional"],
        ["ID solicitud", "request_id", "optional"],
        ["Cantidad", "quantity", "optional"],
        ["Motivo", "reason", "optional"],
      ],
      "/procedures",
      "POST",
      {},
      (v) => {
        const write = v.operation.startsWith("sp_");
        if (write && !confirm("Confirma que deseas modificar los registros."))
          throw new Error("Operación cancelada.");
        return {
          ...Object.fromEntries(Object.entries(v).filter(([, x]) => x !== "")),
          confirm: write,
        };
      },
    );
  el.querySelector("#isolation-demo").onclick = () =>
    form(
      "Prueba de aislamiento (tabla temporal)",
      [
        ["Nivel", "isolation", ["READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE"]],
        ["Resultado", "outcome", ["commit", "rollback"]],
      ],
      "/transactions/demo",
    );
}
function renderSettings() {
  const p = state.preferences || {};
  module().innerHTML = `<div class="settings-layout"><section class="card settings-nav">${["General", "Notificaciones", "Seguridad"].map((t) => `<button data-setting="${t}" class="${state.settings === t ? "active" : ""}">${t}</button>`).join("")}</section><section class="card settings-form" id="preferences"><div class="card-header"><div><p>CONFIGURACIÓN</p><h2>${state.settings === "General" ? "Preferencias generales" : state.settings}</h2></div></div>${
    state.settings === "General"
      ? `<div class="settings-field-grid"><label>Idioma<select id="language" disabled><option>Español</option></select></label><label>Zona horaria<select id="timezone">${[
          ["America/Mexico_City", "Ciudad de México"],
          ["America/Tijuana", "Tijuana"],
          ["America/Cancun", "Cancún"],
        ]
          .map(
            ([id, label]) =>
              `<option value="${id}" ${(p.timezone || "America/Mexico_City") === id ? "selected" : ""}>${label}</option>`,
          )
          .join("")}</select></label></div>`
      : state.settings === "Notificaciones"
        ? `<div class="settings-switches"><label><input type="checkbox" id="notice" ${p.request_updates === false ? "" : "checked"}> Mostrar avisos de solicitudes</label><label><input type="checkbox" id="stock-notice" ${p.stock_alerts === false ? "" : "checked"}> Mostrar avisos de existencias</label></div>`
        : `<p>Cambia tu contraseña para mantener tu cuenta protegida.</p>`
  }</section></div>`;
  module()
    .querySelectorAll("[data-setting]")
    .forEach(
      (b) =>
        (b.onclick = () => {
          state.settings = b.dataset.setting;
          renderSettings();
        }),
    );
}
async function runAction() {
  const p = state.page,
    role = state.user.role;
  if (isHome()) {
    await navigate(
      role === "Administrador" ? "Movimientos" : role === "Trabajador" ? "Entradas" : "Solicitudes",
    );
    return runAction();
  }
  if (p === "Inventario") return form("Nuevo producto", fields.product, "/products");
  if (["Movimientos", "Entradas", "Salidas", "Transferencias", "Existencias"].includes(p)) {
    const kind =
      {
        Entradas: "ENTRADA",
        Salidas: "SALIDA",
        Transferencias: "TRANSFERENCIA",
        Existencias: "ENTRADA",
      }[p] || "ENTRADA";
    if (p === "Existencias") {
      await navigate("Entradas");
      return runAction();
    }
    return form(action(), fields.movement, "/movements", "POST", { kind });
  }
  if (p === "Catálogos")
    return form("Nuevo registro", fields.catalog, "/catalogs/" + state.catalog);
  if (p === "Usuarios") return form("Nuevo usuario", fields.user, "/users");
  if (p === "Incidencias") return form("Nueva incidencia", fields.incident, "/incidents");
  if (p === "Mi perfil")
    return form("Editar perfil", fields.profile, "/profile", "PUT", state.data);
  if (p === "Configuración") {
    if (state.settings === "Seguridad")
      return form("Cambiar contraseña", fields.password, "/auth/password", "PUT");
    const prefs = {};
    const tz = module().querySelector("#timezone");
    if (tz) prefs.timezone = tz.value;
    for (const [id, key] of [
      ["notice", "request_updates"],
      ["stock-notice", "stock_alerts"],
    ]) {
      const e = module().querySelector("#" + id);
      if (e) prefs[key] = e.checked;
    }
    const saved = await api("/settings", "PUT", prefs);
    state.preferences = saved.preferences;
    state.message = "Preferencias guardadas.";
    view.querySelector("#feedback").innerHTML = `<p class="native-success">${state.message}</p>`;
    return;
  }
  if (["Reportes", "Auditoría", "Historial"].includes(p)) return exportTable();
  if (p === "Productos") {
    await navigate("Solicitudes");
    return runAction();
  }
  if (p === "Transacciones" || (p === "Solicitudes" && role === "Cliente")) return orderForm();
  if (p === "Solicitudes") {
    const next = state.rows.find((r) => ["APROBADA", "PREPARACION"].includes(r.status));
    if (next) return renderTransactions(state.rows, next.id);
    throw new Error("No hay solicitudes para atender.");
  }
}
async function orderForm(existing, productId) {
  const admin = state.user.role === "Administrador";
  const opts = await api(admin ? "/transactions/options" : "/requests/options");
  const products = opts.products || [];
  const warehouses = opts.warehouses || [];
  const box = document.createElement("form");
  box.id = "operation-form";
  box.className = "card quick-form native-form";
  module().querySelector("#operation-form")?.remove();
  const ware = warehouses.map((w) => (typeof w === "string" ? w : w.name));
  box.innerHTML = `<h2>${existing ? "Editar transacción" : admin ? "Nueva transacción" : "Nueva solicitud"}</h2><div>${admin ? `<label>Cliente<select name="client_id" required>${opts.clients.map((c) => `<option value="${esc(c.id)}" ${String(existing?.client_id) === String(c.id) ? "selected" : ""}>${esc(c.name)}</option>`).join("")}</select></label>` : ""}${field(["Almacén", "warehouse", ware], existing?.warehouse)}${admin ? field(["Prioridad", "priority", ["BAJA", "MEDIA", "ALTA", "URGENTE"]], existing?.priority || "MEDIA") : ""}${field(["Notas", "notes", "optional"], existing?.notes)}</div><div class="order-items"></div><button type="button" id="add-item">+ Agregar producto</button><footer><button type="button" id="cancel-order">Cancelar</button><button type="submit">Guardar</button></footer>`;
  module().prepend(box);
  const holder = box.querySelector(".order-items");
  const add = (item) => {
    const row = document.createElement("div");
    row.className = "order-item";
    row.innerHTML = `<label>Producto<select name="product_id">${products.map((p) => `<option value="${esc(p.id)}" ${String(item?.product_id) === String(p.id) ? "selected" : ""}>${esc(p.sku + " · " + p.name)}</option>`).join("")}</select></label>${field(["Cantidad", "quantity", "number"], item?.quantity || 1)}${admin ? field(["Costo unitario", "unit_cost", "number"], item?.unit_cost ?? 0) : ""}<button type="button" aria-label="Quitar producto">×</button>`;
    holder.append(row);
    row.querySelector("button").onclick = () => {
      if (holder.children.length > 1) row.remove();
    };
    const select = row.querySelector("select");
    if (admin && !item) {
      const cost = row.querySelector("[name=unit_cost]");
      const update = () =>
        (cost.value = products.find((p) => String(p.id) === select.value)?.unit_cost || 0);
      select.onchange = update;
      update();
    }
  };
  if (existing?.items?.length) existing.items.forEach(add);
  else add(productId ? { product_id: productId, quantity: 1 } : undefined);
  box.querySelector("#add-item").onclick = () => add();
  box.querySelector("#cancel-order").onclick = () => box.remove();
  box.onsubmit = async (e) => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(box));
    const data = {
      warehouse: d.warehouse,
      notes: d.notes,
      items: [...holder.children].map((r) =>
        Object.fromEntries([...r.querySelectorAll("[name]")].map((i) => [i.name, i.value])),
      ),
    };
    if (admin) {
      data.client_id = d.client_id;
      data.priority = d.priority;
    }
    try {
      await api(
        admin ? "/transactions/requests" + (existing ? "/" + existing.id : "") : "/requests/orders",
        existing ? "PUT" : "POST",
        data,
      );
      await navigate(state.page, "", "Solicitud guardada.");
    } catch (err) {
      showError(err);
    }
  };
}
async function rowAction(action, id) {
  const r = state.rows.find((x) => String(x.id) === String(id));
  const p = state.page;
  if (!r) return;
  if (action === "Solicitar") {
    await navigate("Solicitudes");
    return orderForm(undefined, r.id);
  }
  if (p === "Inventario" && action === "Desactivar") {
    if (!confirm("¿Desactivar " + r.name + "?")) return;
    await api("/products/" + id, "DELETE");
    return navigate(p, "", "Producto desactivado.");
  }
  if (p === "Inventario" && action === "Editar") {
    const d = await api("/products/" + id + "/edit");
    return form(
      "Editar producto",
      [
        ["SKU", "sku"],
        ["Nombre", "name"],
        ["ID categoría", "category_id", "number"],
        ["Unidad", "unit"],
        ["Costo unitario", "unit_cost", "number"],
        ["Stock mínimo", "minimum_stock", "number"],
      ],
      "/products/" + id,
      "PUT",
      d,
    );
  }
  if (p === "Catálogos") {
    if (action === "Editar")
      return form(
        "Editar registro",
        fields.catalog,
        "/catalogs/" + state.catalog + "/" + id,
        "PUT",
        r,
      );
    await api("/catalogs/" + state.catalog + "/" + id, "PATCH", { active: action === "Activar" });
    return navigate(p, "", "Registro actualizado.");
  }
  if (action === "Detalle") {
    const d = await api("/requests/" + id);
    module().querySelector(".native-details")?.remove();
    const box = document.createElement("section");
    box.className = "card native-details";
    box.innerHTML = `<h2>${esc(d.folio)} · ${esc(d.status)}</h2><p>${esc(d.notes)}</p>${tableHTML(
      [
        ["SKU", "sku"],
        ["Producto", "name"],
        ["Cantidad", "quantity"],
        ["Surtida", "supplied"],
      ],
      d.items,
      null,
      false,
    )}`;
    module().append(box);
    box.scrollIntoView({ block: "nearest" });
    return;
  }
  if (action === "Editar") return orderForm(r);
  const op = {
    Aprobar: "approve",
    Preparar: "process",
    Entregar: "deliver",
    Cancelar: "cancel",
    "Sin stock": "no-stock",
  }[action];
  if (op) {
    const base = state.user.role === "Cliente" ? "/requests/" : "/transactions/requests/";
    if (["cancel", "no-stock"].includes(op))
      return form(action + " solicitud", [["Motivo", "reason"]], base + id + "/" + op);
    if (!confirm(action + " " + r.folio + "?")) return;
    await api(base + id + "/" + op, "POST");
    await navigate(p, "", "Solicitud actualizada.");
  }
}
function exportTable() {
  const quote = (v) => '"' + String(v ?? "").replace(/"/g, '""') + '"';
  const csv = [
    state.headers.map(([h]) => quote(h)).join(","),
    ...state.rows.map((r) => state.headers.map(([, k]) => quote(r[k])).join(",")),
  ].join("\n");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob(["\ufeff", csv], { type: "text/csv;charset=utf-8" }));
  link.download = state.page + ".csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
api("/auth/me")
  .then((user) => {
    state.user = user;
    return navigate(roles[user.role][1][0][0]);
  })
  .catch(() => loginScreen());
