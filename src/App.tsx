import { useState } from "react";

type Role = "Administrador" | "Trabajador" | "Cliente";
type IconName =
  | "grid"
  | "box"
  | "swap"
  | "tag"
  | "chart"
  | "users"
  | "file"
  | "settings"
  | "search"
  | "bell"
  | "plus"
  | "chevron";

const paths: Record<IconName, React.ReactNode> = {
  grid: <><rect x="3" y="3" width="7" height="7" rx="2" /><rect x="14" y="3" width="7" height="7" rx="2" /><rect x="3" y="14" width="7" height="7" rx="2" /><rect x="14" y="14" width="7" height="7" rx="2" /></>,
  box: <><path d="m4 7 8-4 8 4-8 4-8-4Z" /><path d="m4 7 8 4 8-4v10l-8 4-8-4V7Z" /><path d="M12 11v10" /></>,
  swap: <><path d="M7 7h12l-3-3" /><path d="m19 7-3 3" /><path d="M17 17H5l3 3" /><path d="m5 17 3-3" /></>,
  tag: <><path d="M20 13 13 20l-9-9V4h7l9 9Z" /><circle cx="8.5" cy="8.5" r="1.5" /></>,
  chart: <><path d="M4 20V10" /><path d="M10 20V4" /><path d="M16 20v-7" /><path d="M22 20H2" /></>,
  users: <><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M22 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" /></>,
  file: <><path d="M6 2h9l5 5v15H6Z" /><path d="M14 2v6h6" /><path d="M9 13h6M9 17h6" /></>,
  settings: <><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.7 1.7 0 0 0 .34 1.88l.06.06-2.83 2.83-.06-.06a1.7 1.7 0 0 0-1.88-.34 1.7 1.7 0 0 0-1.03 1.56V21h-4v-.08A1.7 1.7 0 0 0 8.94 19.4a1.7 1.7 0 0 0-1.88.34l-.06.06-2.83-2.83.06-.06A1.7 1.7 0 0 0 4.57 15 1.7 1.7 0 0 0 3 14H3v-4h.08A1.7 1.7 0 0 0 4.6 8.94a1.7 1.7 0 0 0-.34-1.88L4.2 7l2.83-2.83.06.06A1.7 1.7 0 0 0 9 4.57 1.7 1.7 0 0 0 10 3V3h4v.08A1.7 1.7 0 0 0 15.06 4.6a1.7 1.7 0 0 0 1.88-.34L17 4.2 19.83 7l-.06.06a1.7 1.7 0 0 0-.34 1.88A1.7 1.7 0 0 0 21 10h.08v4H21a1.7 1.7 0 0 0-1.6 1Z" /></>,
  search: <><circle cx="11" cy="11" r="7" /><path d="m20 20-4-4" /></>,
  bell: <><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9" /><path d="M10 21h4" /></>,
  plus: <><path d="M12 5v14M5 12h14" /></>,
  chevron: <path d="m9 18 6-6-6-6" />,
};

function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>;
}

const roleContent: Record<Role, { name: string; initials: string; eyebrow: string; menu: [string, IconName, string?][]; metrics: [string, string, string, string][] }> = {
  Administrador: {
    name: "Lucía Herrera",
    initials: "LH",
    eyebrow: "Panel administrativo",
    menu: [["Resumen", "grid"], ["Inventario", "box", "18"], ["Movimientos", "swap"], ["Catálogos", "tag"], ["Reportes", "chart"], ["Usuarios", "users"], ["Auditoría", "file"]],
    metrics: [["Valor del inventario", "$1,284,920", "+8.4%", "vs. mes anterior"], ["Unidades disponibles", "24,680", "+5.2%", "en 3 almacenes"], ["Movimientos hoy", "146", "+12.8%", "92 entradas · 54 salidas"], ["Stock crítico", "18", "6 nuevos", "requieren atención"]],
  },
  Trabajador: {
    name: "Diego Santos",
    initials: "DS",
    eyebrow: "Operación de almacén",
    menu: [["Mi jornada", "grid"], ["Entradas", "box", "7"], ["Salidas", "swap"], ["Transferencias", "swap", "2"], ["Existencias", "chart"], ["Incidencias", "file"]],
    metrics: [["Tareas pendientes", "12", "4 urgentes", "para completar hoy"], ["Entradas registradas", "28", "+640", "unidades recibidas"], ["Salidas registradas", "19", "-382", "unidades entregadas"], ["Transferencias", "6", "2 en ruta", "entre almacenes"]],
  },
  Cliente: {
    name: "Sofía Moreno",
    initials: "SM",
    eyebrow: "Portal de cliente",
    menu: [["Mi resumen", "grid"], ["Productos", "box"], ["Solicitudes", "file", "4"], ["Historial", "chart"], ["Mi perfil", "users"]],
    metrics: [["Solicitudes activas", "4", "2 listas", "para surtir"], ["Productos disponibles", "428", "+24", "nuevos este mes"], ["Último pedido", "#P-1084", "Entregado", "8 de noviembre"], ["Favoritos", "16", "3 alertas", "con stock bajo"]],
  },
};

const stock = [
  ["TM", "Taladro modelo X2", "FER-2048 · Central", "4", "20", "20%"],
  ["GC", "Guantes de carnaza", "SEG-1140 · Norte", "12", "50", "24%"],
  ["PB", "Pintura blanca 19 L", "PIN-0093 · Sur", "7", "25", "28%"],
];

const movements = [
  ["E", "Entrada por compra", "OC-10928 · Almacén Central", "+240", "Hace 8 min", "green"],
  ["S", "Salida a producción", "SAL-03841 · Almacén Norte", "-84", "Hace 24 min", "orange"],
  ["T", "Transferencia recibida", "TR-00219 · Almacén Sur", "+36", "Hace 41 min", "blue"],
];

function Sidebar({ role, setRole }: { role: Role; setRole: (role: Role) => void }) {
  const content = roleContent[role];
  const [active, setActive] = useState(content.menu[0][0]);

  return (
    <aside className="sidebar">
      <div className="logo"><span>A</span><div><strong>Almacén</strong><small>Control de inventario</small></div></div>
      <label className="search"><Icon name="search" size={15} /><input aria-label="Buscar" placeholder="Buscar..." /><kbd>⌘ K</kbd></label>
      <p className="nav-title">MENÚ PRINCIPAL</p>
      <nav>
        {content.menu.map(([label, icon, count]) => (
          <button key={label} className={active === label ? "active" : ""} onClick={() => setActive(label)}>
            <Icon name={icon} size={17} /><span>{label}</span>{count && <b>{count}</b>}
          </button>
        ))}
      </nav>
      <div className="sidebar-bottom">
        <button className="settings"><Icon name="settings" size={17} /> Configuración</button>
        <div className="profile">
          <span>{content.initials}</span>
          <div><strong>{content.name}</strong><small>{role}</small></div>
          <select aria-label="Cambiar rol" value={role} onChange={(event) => setRole(event.target.value as Role)}>
            <option>Administrador</option><option>Trabajador</option><option>Cliente</option>
          </select>
        </div>
      </div>
    </aside>
  );
}

function Chart() {
  return (
    <section className="card chart-card">
      <header className="card-header">
        <div><p>ACTIVIDAD DE INVENTARIO</p><h2>Movimientos mensuales</h2></div>
        <div className="legend"><span><i className="dot blue" />Entradas</span><span><i className="dot gray" />Salidas</span></div>
      </header>
      <div className="chart">
        <div className="y-axis"><span>1,200</span><span>900</span><span>600</span><span>300</span><span>0</span></div>
        <svg viewBox="0 0 760 265" role="img" aria-label="Movimientos mensuales de inventario">
          <defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop stopColor="#2e6bdc" stopOpacity=".2" /><stop offset="1" stopColor="#2e6bdc" stopOpacity="0" /></linearGradient></defs>
          <g className="grid"><path d="M0 15H760M0 70H760M0 125H760M0 180H760M0 235H760" /></g>
          <path className="area" d="M0 195C60 190 105 170 155 176S250 112 320 132s120 5 165-35 115-20 155-4 73-50 120-39v181H0Z" />
          <path className="primary-line" d="M0 195C60 190 105 170 155 176S250 112 320 132s120 5 165-35 115-20 155-4 73-50 120-39" />
          <path className="secondary-line" d="M0 211c82-7 113-19 170-14s94-40 155-31 107-30 169-21 102-28 158-18 72-15 108-13" />
          <circle className="chart-point" cx="640" cy="93" r="6" />
        </svg>
        <div className="x-axis"><span>Ene</span><span>Mar</span><span>May</span><span>Jul</span><span>Sep</span><span>Nov</span></div>
      </div>
    </section>
  );
}

function Warehouses() {
  const values = [["Central", "12,480 unidades", 78], ["Norte", "7,220 unidades", 64], ["Sur", "4,980 unidades", 46]];
  return (
    <section className="card warehouse-card">
      <header className="card-header"><div><p>CAPACIDAD</p><h2>Almacenes</h2></div><button>Administrar</button></header>
      <div className="warehouse-ring"><div><strong>68%</strong><span>ocupación global</span></div></div>
      {values.map(([name, units, value]) => <div className="warehouse" key={name}><div><strong>{name}</strong><span>{units}</span></div><b>{value}%</b><i><em style={{ width: `${value}%` }} /></i></div>)}
    </section>
  );
}

function App() {
  const [role, setRole] = useState<Role>("Administrador");
  const content = roleContent[role];

  return (
    <div className="app-shell">
      <Sidebar role={role} setRole={setRole} />
      <main>
        <header className="topbar">
          <div><p>{content.eyebrow}</p><h1>Buenos días, {content.name.split(" ")[0]}</h1></div>
          <div className="top-actions">
            <button className="icon-button" aria-label="Buscar"><Icon name="search" size={18} /></button>
            <button className="icon-button notification" aria-label="Notificaciones"><Icon name="bell" size={18} /><i>3</i></button>
            <button className="create-button"><Icon name="plus" size={17} /> Nuevo movimiento</button>
          </div>
        </header>

        <section className="metrics">
          {content.metrics.map(([label, value, trend, note], index) => (
            <article key={label} className="metric">
              <div className={`metric-mark mark-${index}`} />
              <p>{label}</p><h2>{value}</h2><span className={index === 3 ? "warning" : ""}>{trend}</span><small>{note}</small>
            </article>
          ))}
        </section>

        <section className="main-grid"><Chart /><Warehouses /></section>

        <section className="bottom-grid">
          <article className="card list-card">
            <header className="card-header"><div><p>ALERTAS</p><h2>Stock bajo</h2></div><button>Ver catálogo <Icon name="chevron" size={13} /></button></header>
            {stock.map(([initials, name, sku, amount, max, width], index) => (
              <div className="stock-row" key={name}>
                <span className={`product-icon p-${index}`}>{initials}</span><div className="item-copy"><strong>{name}</strong><small>{sku}</small></div>
                <div className="stock-progress"><b>{amount} / {max}</b><i><em style={{ width }} /></i></div>
                <button>Reabastecer</button>
              </div>
            ))}
          </article>
          <article className="card list-card">
            <header className="card-header"><div><p>EN TIEMPO REAL</p><h2>Movimientos recientes</h2></div><button>Ver todos <Icon name="chevron" size={13} /></button></header>
            {movements.map(([letter, name, folio, amount, time, tone]) => (
              <div className="movement-row" key={folio}>
                <span className={`movement-icon ${tone}`}>{letter}</span><div className="item-copy"><strong>{name}</strong><small>{folio}</small></div>
                <div className="movement-amount"><b>{amount}</b><small>{time}</small></div>
              </div>
            ))}
          </article>
        </section>
      </main>
    </div>
  );
}

export default App;
