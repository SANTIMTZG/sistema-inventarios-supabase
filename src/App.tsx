import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  api,
  ApiError,
  type DashboardData,
  type MaterialRequest,
  type Movement,
  type Product,
  type ProductEditData,
  type SessionUser,
  type UserAccount,
} from "./api";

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
  | "calendar"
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
  calendar: <><rect x="3" y="5" width="18" height="16" rx="3" /><path d="M7 3v4M17 3v4M3 10h18" /></>,
  bell: <><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9" /><path d="M10 21h4" /></>,
  plus: <><path d="M12 5v14M5 12h14" /></>,
  chevron: <path d="m9 18 6-6-6-6" />,
};

function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>;
}

type DashboardSelectProps = {
  options: string[];
  value?: string;
  defaultValue?: string;
  onChange?: (event: { target: { value: string } }) => void;
  "aria-label"?: string;
  className?: string;
};

function DashboardSelect({
  options,
  value,
  defaultValue,
  onChange,
  "aria-label": ariaLabel,
  className = "",
}: DashboardSelectProps) {
  const [internalValue, setInternalValue] = useState(defaultValue ?? options[0]);
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);
  const selected = value ?? internalValue;

  useEffect(() => {
    const closeOutside = (event: PointerEvent) => {
      if (rootRef.current && !event.composedPath().includes(rootRef.current)) setOpen(false);
    };
    document.addEventListener("pointerdown", closeOutside);
    return () => document.removeEventListener("pointerdown", closeOutside);
  }, []);

  const choose = (nextValue: string) => {
    setInternalValue(nextValue);
    onChange?.({ target: { value: nextValue } });
    setOpen(false);
  };

  return (
    <div ref={rootRef} className={`dashboard-select ${open ? "open" : ""} ${className}`.trim()}>
      <button
        type="button"
        className="dashboard-select-trigger"
        aria-label={ariaLabel}
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((current) => !current)}
        onKeyDown={(event) => {
          if (event.key === "Escape") setOpen(false);
          if (event.key === "ArrowDown") {
            event.preventDefault();
            setOpen(true);
          }
        }}
      >
        <span>{selected}</span>
        <Icon name="chevron" size={13} />
      </button>
      {open && (
        <div className="dashboard-select-menu" role="listbox" aria-label={ariaLabel}>
          {options.map((option) => (
            <button
              type="button"
              role="option"
              aria-selected={option === selected}
              className={option === selected ? "selected" : ""}
              key={option}
              onClick={() => choose(option)}
            >
              <span>{option}</span>
              {option === selected && <i aria-hidden="true" />}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

const roleContent: Record<Role, { name: string; initials: string; eyebrow: string; menu: [string, IconName, string?][]; metrics: [string, string, string, string][] }> = {
  Administrador: {
    name: "Lucía Herrera",
    initials: "LH",
    eyebrow: "Panel administrativo",
    menu: [["Resumen", "grid"], ["Inventario", "box", "18"], ["Movimientos", "swap"], ["Catálogos", "tag"], ["Transacciones", "swap", "3"], ["Reportes", "chart"], ["Usuarios", "users"], ["Auditoría", "file"]],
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

function Sidebar({ role, user, active, setActive, onLogout, onSearch }: { role: Role; user: SessionUser; active: string; setActive: (page: string) => void; onLogout: () => void; onSearch: () => void }) {
  const content = roleContent[role];
  const initials = user.name.split(" ").map((part) => part[0]).join("").slice(0, 2).toUpperCase();

  return (
    <aside className="sidebar">
      <div className="logo"><span>A</span><div><strong>Almacén</strong><small>Control de inventario</small></div></div>
      <button className="search global-search-trigger" onClick={onSearch} aria-label="Abrir búsqueda global"><Icon name="search" size={15} /><span>Buscar...</span><kbd>Ctrl K</kbd></button>
      <p className="nav-title">MENÚ PRINCIPAL</p>
      <nav>
        {content.menu.map(([label, icon]) => (
          <button key={label} className={active === label ? "active" : ""} onClick={() => setActive(label)}>
            <Icon name={icon} size={17} /><span>{label}</span>
          </button>
        ))}
      </nav>
      <div className="sidebar-bottom">
        <button className="settings" onClick={() => setActive("Configuración")}><Icon name="settings" size={17} /> Configuración</button>
        <div className="profile">
          <span>{initials}</span>
          <div><strong>{user.name}</strong><small>{role}</small></div>
        </div>
        <button className="logout-button" onClick={onLogout}>Cerrar sesión</button>
      </div>
    </aside>
  );
}

function LoginScreen({ onLogin }: { onLogin: (user: SessionUser) => void }) {
  const [email, setEmail] = useState("admin@almacen.com");
  const [password, setPassword] = useState("Admin123!");
  const [error, setError] = useState("");

  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (!email || !password) {
      setError("Ingresa tu correo y contraseña.");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      const user = await api<SessionUser>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      onLogin(user);
    } catch (requestError) {
      setError(requestError instanceof ApiError ? requestError.message : "No fue posible iniciar sesión.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="login-page">
      <section className="login-art">
        <div className="login-logo"><span>A</span> ALMACÉN</div>
        <div className="login-message"><p>INVENTARIO MULTI-ALMACÉN</p><h1>Control claro.<br />Decisiones precisas.</h1><span>Gestiona existencias, movimientos y reportes desde una plataforma diseñada para tu operación.</span></div>
        <div className="orb orb-one" /><div className="orb orb-two" />
        <div className="login-proof"><strong>24,680</strong><span>unidades gestionadas en tiempo real</span></div>
      </section>
      <section className="login-panel">
        <form onSubmit={submit}>
          <div className="login-symbol">A</div>
          <p className="login-kicker">ACCESO SEGURO</p>
          <h2>Bienvenido de nuevo</h2>
          <span className="login-subtitle">Ingresa tus credenciales para continuar.</span>
          <label>Correo electrónico<input value={email} onChange={(event) => setEmail(event.target.value)} type="email" placeholder="nombre@empresa.com" /></label>
          <label>Contraseña<div className="password-wrap"><input value={password} onChange={(event) => setPassword(event.target.value)} type="password" placeholder="Ingresa tu contraseña" /></div></label>
          <div className="login-options"><label><input type="checkbox" defaultChecked /> Recordarme</label><button type="button">¿Olvidaste tu contraseña?</button></div>
          {error && <p className="form-error">{error}</p>}
          <button className="login-submit" type="submit" disabled={submitting}>{submitting ? "Verificando..." : "Iniciar sesión"}</button>
          <div className="demo-users"><p>ACCESOS DE DEMOSTRACIÓN</p><button type="button" onClick={() => { setEmail("admin@almacen.com"); setPassword("Admin123!"); }}>Administrador</button><button type="button" onClick={() => { setEmail("operador@almacen.com"); setPassword("Operador123!"); }}>Trabajador</button><button type="button" onClick={() => { setEmail("cliente@almacen.com"); setPassword("Cliente123!"); }}>Cliente</button></div>
        </form>
      </section>
    </div>
  );
}

function PageHeading({ title, description, action, onAction, eyebrow = "GESTIÓN DE INVENTARIO" }: { title: string; description: string; action?: string; onAction?: () => void; eyebrow?: string }) {
  return <div className="module-heading"><div><p>{eyebrow}</p><h2>{title}</h2><span>{description}</span></div>{action && <button onClick={onAction}><Icon name="plus" size={16} />{action}</button>}</div>;
}

function InventoryPage({ role, initialQuery = "" }: { role: Role; initialQuery?: string }) {
  const [query, setQuery] = useState(initialQuery);
  const [warehouse, setWarehouse] = useState("Todos los almacenes");
  const [stockStatus, setStockStatus] = useState("Todos los estados");
  const [page, setPage] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [productRows, setProductRows] = useState<Product[]>([]);
  const [editing, setEditing] = useState<ProductEditData | null>(null);
  const [editBusy, setEditBusy] = useState(false);
  const [draft, setDraft] = useState({ sku: "", name: "", category: "Herramientas", stock: "" });
  const [message, setMessage] = useState("");
  const filtered = productRows.filter((item) => (warehouse === "Todos los almacenes" || item.warehouse === warehouse) && (stockStatus === "Todos los estados" || item.status === stockStatus));
  const pageSize = 25;
  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize));
  const visibleRows = filtered.slice((Math.min(page, pageCount) - 1) * pageSize, Math.min(page, pageCount) * pageSize);

  const refreshProducts = async () => {
    try {
      setProductRows(await api<Product[]>(`/products?search=${encodeURIComponent(query)}`));
    } catch (requestError) {
      setMessage(requestError instanceof ApiError ? requestError.message : "No fue posible cargar el inventario.");
    }
  };

  useEffect(() => {
    setPage(1);
    const timer = window.setTimeout(() => void refreshProducts(), 250);
    return () => window.clearTimeout(timer);
  }, [query, warehouse, stockStatus]);

  const addProduct = async (event: FormEvent) => {
    event.preventDefault();
    if (!draft.sku.trim() || !draft.name.trim() || !draft.stock || Number(draft.stock) < 0) {
      setMessage("Completa SKU, nombre y una existencia válida.");
      return;
    }
    if (productRows.some((item) => item.sku.toLowerCase() === draft.sku.toLowerCase())) {
      setMessage("El SKU ingresado ya existe.");
      return;
    }
    try {
      await api("/products", {
        method: "POST",
        body: JSON.stringify({ ...draft, stock: Number(draft.stock) }),
      });
      await refreshProducts();
      setDraft({ sku: "", name: "", category: "Herramientas", stock: "" });
      setMessage("Producto registrado correctamente.");
      setShowForm(false);
    } catch (requestError) {
      setMessage(requestError instanceof ApiError ? requestError.message : "No fue posible registrar el producto.");
    }
  };

  const removeProduct = async (product: Product) => {
    try {
      await api(`/products/${product.id}`, { method: "DELETE" });
      await refreshProducts();
      setMessage("Producto eliminado correctamente.");
    } catch (requestError) {
      setMessage(requestError instanceof ApiError ? requestError.message : "No fue posible eliminar el producto.");
    }
  };

  const openEdit = async (product: Product) => {
    setEditBusy(true);
    setMessage("");
    setShowForm(false);
    try {
      setEditing(await api<ProductEditData>(`/products/${product.id}/edit`));
    } catch (error) {
      setMessage(error instanceof ApiError ? error.message : "No fue posible cargar el producto.");
    } finally { setEditBusy(false); }
  };

  const saveEdit = async (event: FormEvent) => {
    event.preventDefault();
    if (!editing) return;
    setEditBusy(true);
    setMessage("");
    try {
      const { id, ...payload } = editing.product;
      await api(`/products/${id}`, { method: "PUT", body: JSON.stringify(payload) });
      setEditing(null);
      await refreshProducts();
      setMessage("Producto actualizado correctamente.");
    } catch (error) {
      setMessage(error instanceof ApiError ? error.message : "No fue posible actualizar el producto.");
    } finally { setEditBusy(false); }
  };

  return (
    <div className="module-page">
      <PageHeading
        title={role === "Cliente" ? "Catálogo de productos" : role === "Trabajador" ? "Consulta de existencias" : "Inventario"}
        description={role === "Cliente" ? "Explora los productos disponibles y agrégalos a una nueva solicitud." : role === "Trabajador" ? "Consulta existencias y ubicaciones para realizar tus operaciones." : "Consulta y administra las existencias de todos tus almacenes."}
        action={role === "Administrador" ? "Nuevo producto" : undefined}
        onAction={() => { setEditing(null); setShowForm(!showForm); }}
        eyebrow={role === "Cliente" ? "CATÁLOGO DISPONIBLE" : "GESTIÓN DE INVENTARIO"}
      />
      {message && <div className={message.includes("correctamente") ? "inline-message success" : "inline-message"}><span>{message}</span><button onClick={() => setMessage("")}>×</button></div>}
      {editing && <form className="card quick-form" onSubmit={saveEdit} aria-label="Editar producto">
        <h3>Editar producto</h3>
        <div>
          <label>SKU<input required maxLength={40} value={editing.product.sku} onChange={(e) => setEditing({ ...editing, product: { ...editing.product, sku: e.target.value } })} /></label>
          <label>Nombre del producto<input required maxLength={160} value={editing.product.name} onChange={(e) => setEditing({ ...editing, product: { ...editing.product, name: e.target.value } })} /></label>
          <label>Categoría<select required value={editing.product.category_id} onChange={(e) => setEditing({ ...editing, product: { ...editing.product, category_id: Number(e.target.value) } })}>{editing.categories.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}</select></label>
          <label>Unidad<input required maxLength={30} value={editing.product.unit} onChange={(e) => setEditing({ ...editing, product: { ...editing.product, unit: e.target.value } })} /></label>
          <label>Costo unitario<input required type="number" min="0" step="0.01" value={editing.product.unit_cost} onChange={(e) => setEditing({ ...editing, product: { ...editing.product, unit_cost: Number(e.target.value) } })} /></label>
          <label>Stock mínimo<input required type="number" min="0" step="0.01" value={editing.product.minimum_stock} onChange={(e) => setEditing({ ...editing, product: { ...editing.product, minimum_stock: Number(e.target.value) } })} /></label>
        </div>
        <p>Las existencias se modifican desde Movimientos.</p>
        <footer><button type="button" disabled={editBusy} onClick={() => setEditing(null)}>Cancelar</button><button type="submit" disabled={editBusy}>Guardar cambios</button></footer>
      </form>}
      {showForm && <form className="card quick-form" onSubmit={addProduct}><div><label>SKU<input value={draft.sku} onChange={(event) => setDraft({ ...draft, sku: event.target.value })} placeholder="Ej. FER-2049" /></label><label>Nombre del producto<input value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} placeholder="Descripción del producto" /></label><label>Categoría<DashboardSelect value={draft.category} onChange={(event) => setDraft({ ...draft, category: event.target.value })} options={["Herramientas", "Seguridad", "Materiales"]} /></label><label>Stock inicial<input value={draft.stock} onChange={(event) => setDraft({ ...draft, stock: event.target.value })} type="number" min="0" placeholder="0" /></label></div><footer><button type="button" onClick={() => setShowForm(false)}>Cancelar</button><button type="submit">Guardar producto</button></footer></form>}
      <section className="card table-card">
        <div className="table-tools"><label><Icon name="search" size={15} /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Buscar por nombre, SKU o categoría..." /></label><DashboardSelect value={warehouse} onChange={(event) => setWarehouse(event.target.value)} options={["Todos los almacenes", "Central", "Norte", "Sur"]} /><DashboardSelect value={stockStatus} onChange={(event) => setStockStatus(event.target.value)} options={["Todos los estados", "Disponible", "Bajo", "Agotado"]} /></div>
        <div className="table-wrap"><table><thead><tr><th>Producto</th><th>Categoría</th><th>Almacén</th><th>Existencia</th>{role !== "Cliente" && <th>Costo unitario</th>}<th>Estado</th><th /></tr></thead><tbody>
          {visibleRows.map((product, index) => <tr key={`${product.id}-${product.warehouse}`}><td><div className="table-product"><span className={`product-icon p-${index % 3}`}>{product.name.slice(0, 2).toUpperCase()}</span><div><strong>{product.name}</strong><small>{product.sku}</small></div></div></td><td>{product.category}</td><td>{product.warehouse}</td><td><strong>{product.quantity}</strong> {product.unit}</td>{role !== "Cliente" && <td>{new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" }).format(product.unit_cost)}</td>}<td><b className={`table-status ${product.status.toLowerCase()}`}>{product.status}</b></td><td>{role === "Administrador" ? <div className="row-actions"><button disabled={editBusy} onClick={() => void openEdit(product)}>Editar</button><button className="delete-button" onClick={() => { if (window.confirm(`¿Desactivar ${product.name} en todos los almacenes?`)) void removeProduct(product); }}>Eliminar</button></div> : role === "Cliente" ? <button className="request-item-button">Solicitar</button> : <button className="location-button">Ubicar</button>}</td></tr>)}
        </tbody></table></div>
        <footer className="table-footer"><span>Mostrando {visibleRows.length} de {filtered.length} existencias consultadas{productRows.length === 500 ? " (límite 500; usa búsqueda)" : ""}</span><div><button disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Anterior</button><b>{Math.min(page, pageCount)} / {pageCount}</b><button disabled={page >= pageCount} onClick={() => setPage((p) => p + 1)}>Siguiente</button></div></footer>
      </section>
    </div>
  );
}

function DateFilter({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const outside = (event: PointerEvent) => { if (root.current && !event.composedPath().includes(root.current)) setOpen(false); };
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, []);
  const [month, setMonth] = useState(() => new Date(`${value || mexicoDate(new Date())}T12:00:00`));
  const start = new Date(month.getFullYear(), month.getMonth(), 1);
  const days = Array.from({ length: 42 }, (_, i) => new Date(start.getFullYear(), start.getMonth(), i + 1 - start.getDay(), 12));
  const key = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const choose = (date: string) => { onChange(date); setOpen(false); };
  return <div ref={root} className="date-filter" onKeyDown={(e) => { if (e.key === "Escape") setOpen(false); }}>
    <button type="button" className="date-trigger" aria-label="Filtrar por fecha" aria-expanded={open} onClick={() => setOpen(!open)}><span>{value ? value.split("-").reverse().join("/") : "dd/mm/aaaa"}</span><Icon name="calendar" size={15} /></button>
    {open && <div className="date-popover" role="dialog" aria-label="Seleccionar fecha">
      <header><button type="button" aria-label="Mes anterior" onClick={() => setMonth(new Date(start.getFullYear(), start.getMonth() - 1, 1))}>‹</button><strong>{start.toLocaleDateString("es-MX", { month: "long", year: "numeric" })}</strong><button type="button" aria-label="Mes siguiente" onClick={() => setMonth(new Date(start.getFullYear(), start.getMonth() + 1, 1))}>›</button></header>
      <div className="date-grid">{["Do", "Lu", "Ma", "Mi", "Ju", "Vi", "Sá"].map((day) => <span key={day}>{day}</span>)}{days.map((day) => <button type="button" key={key(day)} aria-label={day.toLocaleDateString("es-MX", { dateStyle: "full" })} aria-pressed={key(day) === value} className={`${day.getMonth() !== start.getMonth() ? "other-month" : ""} ${key(day) === value ? "selected-day" : ""} ${key(day) === mexicoDate(new Date()) ? "today" : ""}`} onClick={() => choose(key(day))}>{day.getDate()}</button>)}</div>
      <footer><button type="button" onClick={() => choose("")}>Borrar</button><button type="button" onClick={() => choose(mexicoDate(new Date()))}>Hoy</button></footer>
    </div>}
  </div>;
}

function mexicoDate(date: Date) {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Mexico_City", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(date);
  const part = (type: string) => parts.find((p) => p.type === type)?.value;
  return `${part("year")}-${part("month")}-${part("day")}`;
}

function MovementsPage({ title = "Movimientos" }: { title?: string }) {
  const fixedKind = ({ Entradas: "ENTRADA", Salidas: "SALIDA", Transferencias: "TRANSFERENCIA" } as Record<string, string>)[title];
  const [showForm, setShowForm] = useState(false);
  const [rows, setRows] = useState<Movement[]>([]);
  const [movementSearch, setMovementSearch] = useState("");
  const [movementKind, setMovementKind] = useState(fixedKind || "Todos los tipos");
  const [movementDate, setMovementDate] = useState("");
  const shownMovements = rows.filter((row) => (movementKind === "Todos los tipos" || row.kind === movementKind) && `${row.folio} ${row.concept}`.toLowerCase().includes(movementSearch.toLowerCase()) && (!movementDate || mexicoDate(new Date(row.created_at)) === movementDate));
  const [draft, setDraft] = useState({ type: fixedKind || "ENTRADA", warehouse: "Central", targetWarehouse: "Norte", product: "", quantity: "", notes: "" });
  const [message, setMessage] = useState("");
  const refreshMovements = async () => {
    try {
      setRows(await api<Movement[]>("/movements"));
    } catch (requestError) {
      setMessage(requestError instanceof ApiError ? requestError.message : "No fue posible cargar los movimientos.");
    }
  };
  useEffect(() => {
    void refreshMovements();
  }, []);
  const addMovement = async (event: FormEvent) => {
    event.preventDefault();
    if (!draft.product.trim() || !draft.quantity || Number(draft.quantity) <= 0) {
      setMessage("Selecciona un producto e ingresa una cantidad mayor a cero.");
      return;
    }
    try {
      await api("/movements", {
        method: "POST",
        body: JSON.stringify({
          kind: draft.type,
          warehouse: draft.warehouse,
          target_warehouse: draft.type === "TRANSFERENCIA" ? draft.targetWarehouse : null,
          product: draft.product,
          quantity: Number(draft.quantity),
          notes: draft.notes,
        }),
      });
      await refreshMovements();
      setDraft({ type: fixedKind || "ENTRADA", warehouse: "Central", targetWarehouse: "Norte", product: "", quantity: "", notes: "" });
      setShowForm(false);
      setMessage("Transacción registrada. Las existencias fueron actualizadas.");
    } catch (requestError) {
      setMessage(requestError instanceof ApiError ? requestError.message : "No fue posible registrar la transacción.");
    }
  };
  return <div className="module-page">
    <PageHeading title={title} description="Registra y consulta todas las operaciones de inventario." action="Registrar movimiento" onAction={() => setShowForm(!showForm)} />
    {message && <div className={message.startsWith("Transacción") ? "inline-message success" : "inline-message"}><span>{message}</span><button onClick={() => setMessage("")}>×</button></div>}
    {showForm && <form className="card quick-form movement-form" onSubmit={addMovement}><div><label>Tipo<DashboardSelect value={draft.type} onChange={(event) => setDraft({ ...draft, type: event.target.value })} options={["ENTRADA", "SALIDA", "TRANSFERENCIA", "AJUSTE"]} /></label><label>{draft.type === "TRANSFERENCIA" ? "Almacén origen" : "Almacén"}<DashboardSelect value={draft.warehouse} onChange={(event) => setDraft({ ...draft, warehouse: event.target.value })} options={["Central", "Norte", "Sur"]} /></label>{draft.type === "TRANSFERENCIA" && <label>Almacén destino<DashboardSelect value={draft.targetWarehouse} onChange={(event) => setDraft({ ...draft, targetWarehouse: event.target.value })} options={["Central", "Norte", "Sur"]} /></label>}<label>Producto<input value={draft.product} onChange={(event) => setDraft({ ...draft, product: event.target.value })} placeholder="SKU o nombre del producto" /></label><label>Cantidad<input value={draft.quantity} onChange={(event) => setDraft({ ...draft, quantity: event.target.value })} type="number" min="1" placeholder="0" /></label></div><label>Notas<textarea value={draft.notes} onChange={(event) => setDraft({ ...draft, notes: event.target.value })} placeholder="Agrega una referencia u observación..." /></label><footer><button type="button" onClick={() => setShowForm(false)}>Cancelar</button><button type="submit">Confirmar transacción</button></footer></form>}
    <section className="card table-card"><div className="table-tools"><label><Icon name="search" size={15} /><input value={movementSearch} onChange={(e) => setMovementSearch(e.target.value)} placeholder="Buscar por folio o concepto..." /></label><DashboardSelect value={movementKind} onChange={(e) => setMovementKind(e.target.value)} options={["Todos los tipos", "ENTRADA", "SALIDA", "TRANSFERENCIA", "AJUSTE"]} /><DateFilter value={movementDate} onChange={setMovementDate} /></div>
      <div className="table-wrap"><table><thead><tr><th>Tipo</th><th>Folio</th><th>Concepto</th><th>Almacén</th><th>Cantidad</th><th>Responsable</th><th>Fecha</th></tr></thead><tbody>{shownMovements.map((movement) => <tr key={`${movement.folio}-${movement.concept}`}><td><b className={`movement-type ${movement.kind.toLowerCase()}`}>{movement.kind}</b></td><td><strong>{movement.folio}</strong></td><td>{movement.concept}</td><td>{movement.warehouse}</td><td><strong>{movement.kind === "SALIDA" ? "-" : "+"}{movement.quantity}</strong></td><td>{movement.owner}</td><td>{new Intl.DateTimeFormat("es-MX", { dateStyle: "medium", timeStyle: "short" }).format(new Date(movement.created_at))}</td></tr>)}</tbody></table></div>
    </section>
  </div>;
}

function UsersPage() {
  const [users, setUsers] = useState<UserAccount[]>([]);
  const [showForm, setShowForm] = useState(false);
  const initialDraft = { name: "", email: "", role: "Trabajador", warehouse: "Central", password: "" };
  const [draft, setDraft] = useState(initialDraft);
  const [message, setMessage] = useState("");
  const [query, setQuery] = useState("");
  const [roleFilter, setRoleFilter] = useState("Todos los roles");
  const [statusFilter, setStatusFilter] = useState("Todos los estados");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const filtered = users.filter((u) => `${u.name} ${u.email}`.toLowerCase().includes(query.toLowerCase()) && (roleFilter === "Todos los roles" || u.role === roleFilter) && (statusFilter === "Todos los estados" || u.active === (statusFilter === "Activo")));
  const refresh = async () => {
    setLoading(true);
    try { setUsers(await api<UserAccount[]>("/users")); }
    catch (error) { setMessage(error instanceof ApiError ? error.message : "No fue posible consultar los usuarios."); }
    finally { setLoading(false); }
  };
  useEffect(() => { void refresh(); }, []);
  const addUser = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true); setMessage("");
    try {
      await api("/users", { method: "POST", body: JSON.stringify({ ...draft, warehouse: draft.role === "Trabajador" ? draft.warehouse : null }) });
      setDraft(initialDraft); setShowForm(false);
      setMessage("Usuario creado correctamente.");
      await refresh();
    } catch (error) { setMessage(error instanceof ApiError ? error.message : "No fue posible crear el usuario."); }
    finally { setBusy(false); }
  };
  return <div className="module-page">
    <PageHeading title="Usuarios y permisos" description="Administra cuentas, roles y el alcance de acceso al sistema." action="Nuevo usuario" onAction={() => setShowForm(!showForm)} />
    <section className="permission-strip">{[["Administrador", "Administradores"], ["Trabajador", "Trabajadores"], ["Cliente", "Clientes"]].map(([role, label]) => <div key={role}><strong>{loading ? "—" : users.filter((u) => u.role === role && u.active).length}</strong><span>{label} activos</span></div>)}<div><strong>{loading ? "—" : users.filter((u) => !u.active).length}</strong><span>Suspendidos</span></div></section>
    {message && <div className={message.startsWith("Usuario creado") ? "inline-message success" : "inline-message"}><span>{message}</span><button onClick={() => setMessage("")}>×</button></div>}
    {showForm && <form className="card quick-form" onSubmit={addUser}><div><label>Nombre completo<input required maxLength={160} value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} placeholder="Nombre del usuario" /></label><label>Correo electrónico<input required maxLength={180} value={draft.email} onChange={(event) => setDraft({ ...draft, email: event.target.value })} type="email" placeholder="correo@empresa.com" /></label><label>Rol<DashboardSelect value={draft.role} onChange={(event) => setDraft({ ...draft, role: event.target.value })} options={["Administrador", "Trabajador", "Cliente"]} /></label>{draft.role === "Trabajador" && <label>Almacén asignado<DashboardSelect value={draft.warehouse} onChange={(event) => setDraft({ ...draft, warehouse: event.target.value })} options={["Central", "Norte", "Sur"]} /></label>}<label>Contraseña inicial<input required minLength={12} maxLength={72} type="password" autoComplete="new-password" value={draft.password} onChange={(event) => setDraft({ ...draft, password: event.target.value })} placeholder="Mínimo 12 caracteres" /></label></div><footer><button type="button" disabled={busy} onClick={() => { setShowForm(false); setDraft(initialDraft); }}>Cancelar</button><button type="submit" disabled={busy}>Crear usuario</button></footer></form>}
    <section className="card table-card"><div className="table-tools"><label><Icon name="search" size={15} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Buscar usuario por nombre o correo..." /></label><DashboardSelect value={roleFilter} onChange={(e) => setRoleFilter(e.target.value)} options={["Todos los roles", "Administrador", "Trabajador", "Cliente"]} /><DashboardSelect value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} options={["Todos los estados", "Activo", "Suspendido"]} /></div><div className="table-wrap"><table><thead><tr><th>Usuario</th><th>Rol</th><th>Almacén asignado</th><th>Estado</th><th>Último acceso</th></tr></thead><tbody>{filtered.map((u, index) => <tr key={u.id}><td><div className="table-product"><span className={`user-avatar u-${index % 3}`}>{u.name.split(" ").map((p) => p[0]).join("").slice(0, 2).toUpperCase()}</span><div><strong>{u.name}</strong><small>{u.email}</small></div></div></td><td><b className="role-badge">{u.role}</b></td><td>{u.warehouse ?? (u.role === "Administrador" ? "General" : "—")}</td><td><b className={`table-status ${u.active ? "disponible" : "crítico"}`}>{u.active ? "Activo" : "Suspendido"}</b></td><td>{u.last_login_at ? new Date(u.last_login_at).toLocaleString("es-MX") : "Sin acceso"}</td></tr>)}</tbody></table></div><footer className="table-footer">{loading ? "Consultando usuarios…" : `${filtered.length} de ${users.length} cuentas`}</footer></section>
  </div>;
}

function AuditPage() {
  const events = [
    ["10:42", "Lucía Herrera", "Creó una entrada de inventario", "OC-10928", "Transacción"],
    ["10:18", "Diego Santos", "Confirmó una salida", "SAL-03841", "Transacción"],
    ["09:56", "Carlos Méndez", "Actualizó un producto", "FER-2048", "Modificación"],
    ["09:32", "Sistema", "Ejecutó alerta de stock mínimo", "18 productos", "Automático"],
    ["08:15", "Ana Torres", "Inició sesión", "Almacén Norte", "Acceso"],
  ];
  return <div className="module-page"><PageHeading title="Auditoría" description="Revisa las operaciones y accesos registrados en el sistema." action="Exportar bitácora" /><section className="audit-layout"><article className="card audit-card"><header className="card-header"><div><p>ACTIVIDAD RECIENTE</p><h2>Bitácora del sistema</h2></div><button>Hoy, 12 noviembre</button></header>{events.map(([time, user, action, entity, type]) => <div className="audit-event" key={`${time}-${action}`}><time>{time}</time><i /><div><strong>{action}</strong><span><b>{user}</b> · {entity}</span></div><em>{type}</em></div>)}</article><aside className="card security-card"><span className="catalog-icon"><Icon name="settings" /></span><h3>Estado de seguridad</h3><strong>Sin incidencias</strong><p>Todos los accesos recientes cumplen las políticas configuradas.</p><div><span>Intentos fallidos</span><b>2</b></div><div><span>Sesiones activas</span><b>14</b></div><div><span>Operaciones hoy</span><b>146</b></div></aside></section></div>;
}

function RequestsPage() {
  const [showForm, setShowForm] = useState(false);
  const [sent, setSent] = useState(false);
  const [requests, setRequests] = useState<MaterialRequest[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [draft, setDraft] = useState({ product: "", quantity: "1", notes: "" });
  const [error, setError] = useState("");
  const refreshRequests = async () => {
    try {
      setRequests(await api<MaterialRequest[]>("/requests"));
    } catch (requestError) {
      setError(requestError instanceof ApiError ? requestError.message : "No fue posible cargar las solicitudes.");
    }
  };
  useEffect(() => {
    void refreshRequests();
    api<Product[]>("/products").then((rows) => {
      const unique = rows.filter((row, index) => rows.findIndex((item) => item.id === row.id) === index);
      setProducts(unique);
      setDraft((current) => ({ ...current, product: current.product || unique[0]?.name || "" }));
    }).catch(() => setProducts([]));
  }, []);
  const submitRequest = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      await api("/requests", {
        method: "POST",
        body: JSON.stringify({ ...draft, warehouse: "Central", quantity: Number(draft.quantity) }),
      });
      await refreshRequests();
      setShowForm(false);
      setSent(true);
    } catch (requestError) {
      setError(requestError instanceof ApiError ? requestError.message : "No fue posible enviar la solicitud.");
    }
  };
  const statusLabel = (value: string) => value.toLowerCase().replace(/_/g, " ").replace(/^\w/, (letter) => letter.toUpperCase());
  const progressFor = (value: string) => ({ BORRADOR: 10, ENVIADA: 25, APROBADA: 45, PREPARACION: 72, ENTREGADA: 100, CANCELADA: 0 }[value] ?? 0);
  return <div className="module-page">
    <PageHeading title="Mis solicitudes" description="Crea solicitudes de material y consulta su avance." action="Nueva solicitud" onAction={() => setShowForm(!showForm)} eyebrow="PORTAL DE CLIENTE" />
    {sent && <div className="inline-message success"><span>Solicitud enviada correctamente. Recibirás una notificación cuando sea aprobada.</span><button onClick={() => setSent(false)}>×</button></div>}
    {error && <div className="inline-message"><span>{error}</span><button onClick={() => setError("")}>×</button></div>}
    {showForm && <form className="card request-form" onSubmit={submitRequest}><header><div><p>NUEVA SOLICITUD</p><h3>Selecciona los materiales requeridos</h3></div><span>Borrador</span></header><div className="request-fields"><label>Producto<DashboardSelect value={draft.product} onChange={(event) => setDraft({ ...draft, product: event.target.value })} options={products.map((product) => product.name)} /></label><label>Cantidad<input type="number" min="1" value={draft.quantity} onChange={(event) => setDraft({ ...draft, quantity: event.target.value })} /></label><button type="submit">Agregar producto</button></div>{draft.product && <div className="request-line"><span className="product-icon">{draft.product.slice(0, 2).toUpperCase()}</span><div><strong>{draft.product}</strong><small>Solicitud para Almacén Central</small></div><label>Cantidad<input type="number" min="1" value={draft.quantity} onChange={(event) => setDraft({ ...draft, quantity: event.target.value })} /></label></div>}<label className="request-notes">Notas para el almacén<textarea value={draft.notes} onChange={(event) => setDraft({ ...draft, notes: event.target.value })} placeholder="Indica una fecha requerida o instrucciones de entrega..." /></label><footer><button type="button" onClick={() => setShowForm(false)}>Cancelar</button><button type="submit">Enviar solicitud</button></footer></form>}
    <section className="request-grid">{requests.map((request, index) => { const progress = progressFor(request.status); return <article className="card request-card" key={request.id}><header><span className={`movement-icon ${index === 0 ? "blue" : "green"}`}>P</span><div><p>SOLICITUD</p><h3>{request.folio}</h3></div><b className={`table-status ${request.status === "ENTREGADA" ? "disponible" : "bajo"}`}>{statusLabel(request.status)}</b></header><div className="request-meta"><span>{request.items} artículos · {request.quantity} unidades</span><span>{new Intl.DateTimeFormat("es-MX", { dateStyle: "medium" }).format(new Date(request.updated_at))}</span></div><div className="request-progress"><i><em style={{ width: `${progress}%` }} /></i><b>{progress}%</b></div><button>Ver detalle <Icon name="chevron" size={13} /></button></article>; })}</section>
  </div>;
}

function ClientHistoryPage() {
  return <div className="module-page"><PageHeading title="Historial de solicitudes" description="Consulta solicitudes finalizadas, canceladas y entregas anteriores." eyebrow="PORTAL DE CLIENTE" /><section className="history-stats"><article><span>Solicitudes totales</span><strong>38</strong><small>Últimos 12 meses</small></article><article><span>Artículos recibidos</span><strong>264</strong><small>En 31 entregas</small></article><article><span>Tiempo promedio</span><strong>2.4 días</strong><small>-0.6 días este mes</small></article></section><section className="card table-card"><div className="table-tools"><label><Icon name="search" size={15} /><input placeholder="Buscar por folio o producto..." /></label><DashboardSelect options={["Todos los estados", "Entregado", "Cancelado"]} /><input className="date-input" type="month" defaultValue="2025-11" /></div><div className="table-wrap"><table><thead><tr><th>Folio</th><th>Fecha</th><th>Artículos</th><th>Almacén</th><th>Estado</th><th>Recibido por</th><th /></tr></thead><tbody>{[["#P-1084", "8 nov 2025", "8", "Central", "Entregado", "Sofía Moreno"], ["#P-1069", "28 oct 2025", "5", "Norte", "Entregado", "Sofía Moreno"], ["#P-1052", "14 oct 2025", "12", "Central", "Entregado", "Carlos Ruiz"], ["#P-1038", "2 oct 2025", "3", "Sur", "Cancelado", "—"]].map((row) => <tr key={row[0]}>{row.slice(0, 4).map((cell) => <td key={cell}>{cell}</td>)}<td><b className={`table-status ${row[4] === "Entregado" ? "disponible" : "crítico"}`}>{row[4]}</b></td><td>{row[5]}</td><td><button className="location-button">Detalle</button></td></tr>)}</tbody></table></div></section></div>;
}

function ProfilePage() {
  const [saved, setSaved] = useState(false);
  return <div className="module-page"><PageHeading title="Mi perfil" description="Administra tus datos personales y preferencias de notificación." eyebrow="PORTAL DE CLIENTE" /><section className="profile-layout"><aside className="card profile-summary"><div className="large-avatar">SM</div><h3>Sofía Moreno</h3><p>Cliente desde enero de 2024</p><span className="table-status disponible">Cuenta activa</span><div><span>Solicitudes</span><b>38</b></div><div><span>Último acceso</span><b>Hoy, 10:32</b></div></aside><form className="card profile-form" onSubmit={(event) => { event.preventDefault(); setSaved(true); }}><header><p>INFORMACIÓN PERSONAL</p><h3>Datos de contacto</h3></header>{saved && <div className="inline-message success">Cambios guardados correctamente.</div>}<div><label>Nombre completo<input defaultValue="Sofía Moreno" /></label><label>Correo electrónico<input type="email" defaultValue="cliente@almacen.com" /></label><label>Teléfono<input defaultValue="+52 55 1234 8890" /></label><label>Empresa<input defaultValue="Industrias Moreno" /></label></div><fieldset><legend>Preferencias</legend><label className="toggle-row"><span><strong>Actualizaciones de solicitudes</strong><small>Recibir cambios de estado por correo</small></span><input type="checkbox" defaultChecked /></label><label className="toggle-row"><span><strong>Alertas de disponibilidad</strong><small>Avisar cuando un favorito vuelva a tener stock</small></span><input type="checkbox" defaultChecked /></label></fieldset><footer><button type="submit">Guardar cambios</button></footer></form></section></div>;
}

function IncidentsPage() {
  const [open, setOpen] = useState(false);
  return <div className="module-page"><PageHeading title="Incidencias" description="Reporta diferencias, daños o problemas encontrados durante la operación." action="Nueva incidencia" onAction={() => setOpen(!open)} eyebrow="OPERACIÓN DE ALMACÉN" />{open && <form className="card quick-form movement-form" onSubmit={(event) => { event.preventDefault(); setOpen(false); }}><div><label>Tipo<DashboardSelect options={["Diferencia de inventario", "Producto dañado", "Ubicación incorrecta"]} /></label><label>Prioridad<DashboardSelect options={["Media", "Alta", "Baja"]} /></label><label>Producto<input placeholder="SKU o nombre" /></label><label>Almacén<DashboardSelect options={["Central", "Norte", "Sur"]} /></label></div><label>Descripción<textarea placeholder="Describe lo ocurrido..." /></label><footer><button type="button" onClick={() => setOpen(false)}>Cancelar</button><button type="submit">Enviar reporte</button></footer></form>}<section className="incident-board">{[["INC-204", "Diferencia en conteo físico", "Taladro modelo X2 · Central", "Alta", "En revisión"], ["INC-201", "Empaque dañado", "Pintura blanca 19 L · Sur", "Media", "Asignada"], ["INC-198", "Ubicación incorrecta", "Cable THW calibre 12 · Norte", "Baja", "Resuelta"]].map(([folio, title, detail, priority, status], index) => <article className="card incident-card" key={folio}><div className={`incident-line i-${index}`} /><header><span>{folio}</span><b className={`table-status ${index === 2 ? "disponible" : "bajo"}`}>{status}</b></header><h3>{title}</h3><p>{detail}</p><footer><span>Prioridad: <b>{priority}</b></span><span>{index === 2 ? "Cerrada el 10 nov" : "Actualizada hoy"}</span></footer></article>)}</section></div>;
}

function SettingsPage({ role }: { role: Role }) {
  return <div className="module-page"><PageHeading title="Configuración" description="Personaliza la experiencia y las preferencias de tu cuenta." eyebrow="PREFERENCIAS DEL SISTEMA" /><section className="settings-layout"><nav className="card settings-nav"><button className="active">General</button><button>Notificaciones</button><button>Seguridad</button>{role === "Administrador" && <><button>Reglas de inventario</button><button>Integraciones</button></>}</nav><form className="card settings-form"><header><p>CONFIGURACIÓN GENERAL</p><h3>Preferencias de visualización</h3></header><label>Idioma<DashboardSelect options={["Español", "English"]} /></label><label>Zona horaria<DashboardSelect options={["Ciudad de México (GMT-6)", "Bogotá (GMT-5)"]} /></label><label>Formato de fecha<DashboardSelect options={["DD / MM / AAAA", "MM / DD / AAAA"]} /></label><div className="settings-switches"><label className="toggle-row"><span><strong>Vista compacta</strong><small>Reduce el espacio vertical de tablas y listas</small></span><input type="checkbox" /></label><label className="toggle-row"><span><strong>Confirmar operaciones críticas</strong><small>Solicita confirmación antes de eliminar o ajustar</small></span><input type="checkbox" defaultChecked /></label></div><footer><button type="button">Guardar preferencias</button></footer></form></section></div>;
}

function ClientOverview({ onNavigate, requests }: { onNavigate: (page: string) => void; requests: MaterialRequest[] }) {
  const current = requests.find((r) => !["ENTREGADA", "CANCELADA"].includes(r.status));
  return <><section className="client-order card"><div><p>SOLICITUD EN CURSO</p><h2>{current?.folio ?? "Sin solicitudes activas"}</h2><span>{current ? `${current.status} · ${current.warehouse} · ${current.quantity} unidades` : "No hay solicitudes pendientes de completar."}</span></div></section><section className="bottom-grid"><article className="card list-card"><header className="card-header"><div><p>CATÁLOGO</p><h2>Productos disponibles</h2></div><button onClick={() => onNavigate("Productos")}>Ver productos <Icon name="chevron" size={13} /></button></header></article><article className="card list-card"><header className="card-header"><div><p>ACTIVIDAD</p><h2>Solicitudes recientes</h2></div><button onClick={() => onNavigate("Solicitudes")}>Ver todas <Icon name="chevron" size={13} /></button></header>{requests.slice(0, 3).map((r) => <div className="movement-row" key={r.id}><span className="movement-icon blue">P</span><div className="item-copy"><strong>{r.folio}</strong><small>{r.items} artículos</small></div><b className={`table-status ${r.status === "ENTREGADA" ? "disponible" : "bajo"}`}>{r.status}</b></div>)}</article></section></>;
}

function CatalogManagementPage() {
  const [catalog, setCatalog] = useState("Categorías");
  const [showForm, setShowForm] = useState(false);
  const catalogRows: Record<string, string[][]> = {
    Categorías: [["CAT-001", "Herramientas", "142", "Activo"], ["CAT-002", "Seguridad", "126", "Activo"], ["CAT-003", "Materiales", "98", "Activo"], ["CAT-004", "Eléctrico", "62", "Activo"]],
    Almacenes: [["ALM-001", "Central", "12,480", "Activo"], ["ALM-002", "Norte", "7,220", "Activo"], ["ALM-003", "Sur", "4,980", "Activo"]],
    Proveedores: [["PRV-018", "Suministros del Centro", "84", "Activo"], ["PRV-024", "Industrial del Norte", "46", "Activo"], ["PRV-031", "Seguridad Integral", "32", "Suspendido"]],
    Unidades: [["UNI-001", "Pieza", "286", "Activo"], ["UNI-002", "Caja", "74", "Activo"], ["UNI-003", "Litro", "68", "Activo"]],
  };
  return <div className="module-page"><PageHeading title="Administración de catálogos" description="Gestiona la información maestra utilizada en todos los procesos." action="Nuevo registro" onAction={() => setShowForm(!showForm)} /><section className="catalog-tabs">{Object.keys(catalogRows).map((item) => <button className={catalog === item ? "active" : ""} key={item} onClick={() => setCatalog(item)}>{item}<span>{catalogRows[item].length}</span></button>)}</section>{showForm && <form className="card quick-form" onSubmit={(event) => { event.preventDefault(); setShowForm(false); }}><div><label>Código<input placeholder="Generado automáticamente" /></label><label>Nombre<input placeholder={`Nombre de ${catalog.toLowerCase()}`} /></label><label>Descripción<input placeholder="Descripción opcional" /></label><label>Estado<DashboardSelect options={["Activo", "Inactivo"]} /></label></div><footer><button type="button" onClick={() => setShowForm(false)}>Cancelar</button><button type="submit">Guardar registro</button></footer></form>}<section className="card table-card"><div className="table-tools"><label><Icon name="search" size={15} /><input placeholder={`Buscar en ${catalog.toLowerCase()}...`} /></label><DashboardSelect options={["Todos los estados", "Activo", "Inactivo"]} /></div><div className="table-wrap"><table><thead><tr><th>Código</th><th>Nombre</th><th>Registros asociados</th><th>Estado</th><th>Última modificación</th><th /></tr></thead><tbody>{catalogRows[catalog].map(([code, name, count, status], index) => <tr key={code}><td><strong>{code}</strong></td><td><div className="table-product"><span className={`catalog-mini c-${index % 4}`}>{name.slice(0, 2).toUpperCase()}</span><strong>{name}</strong></div></td><td>{count}</td><td><b className={`table-status ${status === "Activo" ? "disponible" : "crítico"}`}>{status}</b></td><td>{index === 0 ? "Hoy, 10:28" : "8 nov 2025"}</td><td><div className="row-actions"><button>Editar</button><button>Desactivar</button></div></td></tr>)}</tbody></table></div></section></div>;
}

function TransactionsPage() {
  const [transactions, setTransactions] = useState([
    ["TX-8F21", "Entrada OC-10930", "Lucía Herrera", "2 operaciones", "En curso", "10:48:12"],
    ["TX-7A94", "Transferencia TR-00221", "Diego Santos", "4 operaciones", "Pendiente", "10:44:08"],
    ["TX-6C18", "Ajuste AJ-00843", "Ana Torres", "1 operación", "Pendiente", "10:39:51"],
  ]);
  const [log, setLog] = useState("Selecciona una transacción para revisar sus operaciones.");
  const resolve = (id: string, action: "Confirmada" | "Revertida") => {
    setTransactions((current) => current.filter((item) => item[0] !== id));
    setLog(`${id} fue ${action.toLowerCase()} correctamente. ${action === "Revertida" ? "Los cambios fueron deshechos mediante ROLLBACK." : "Los cambios fueron guardados mediante COMMIT."}`);
  };
  return <div className="module-page"><PageHeading title="Administración de transacciones" description="Supervisa operaciones activas y controla su confirmación o reversión." eyebrow="CONTROL DE CONSISTENCIA" /><section className="transaction-metrics"><article><i className="green" /><span>Confirmadas hoy</span><strong>142</strong><small>97.3% exitosas</small></article><article><i className="amber" /><span>Pendientes</span><strong>{transactions.length}</strong><small>Requieren revisión</small></article><article><i className="red" /><span>Revertidas</span><strong>4</strong><small>2.7% del total</small></article><article><i className="blue" /><span>Tiempo promedio</span><strong>184 ms</strong><small>-12 ms vs. ayer</small></article></section><div className="transaction-layout"><section className="card transaction-list"><header className="card-header"><div><p>TRANSACCIONES ACTIVAS</p><h2>Cola de operaciones</h2></div><button>Actualizar</button></header>{transactions.length === 0 ? <div className="empty-state"><strong>Sin transacciones pendientes</strong><span>Todas las operaciones fueron resueltas.</span></div> : transactions.map(([id, name, user, operations, status, time], index) => <article key={id} onClick={() => setLog(`${id}: BEGIN → validar permisos → bloquear existencias → ejecutar ${operations} → esperando confirmación.`)}><span className={`transaction-pulse p-${index}`} /><div><strong>{name}</strong><small>{id} · {user}</small></div><div><b>{operations}</b><small>{time}</small></div><em>{status}</em><div className="transaction-actions"><button onClick={(event) => { event.stopPropagation(); resolve(id, "Revertida"); }}>Rollback</button><button onClick={(event) => { event.stopPropagation(); resolve(id, "Confirmada"); }}>Commit</button></div></article>)}</section><aside className="card transaction-console"><header><span>CONSOLA DE TRANSACCIÓN</span><i>● conectada</i></header><pre>{log}</pre><div><span>Nivel de aislamiento</span><b>READ COMMITTED</b></div><div><span>Bloqueos activos</span><b>{transactions.length}</b></div><div><span>Tiempo máximo</span><b>30 segundos</b></div></aside></div></div>;
}

function ReportsPage() {
  const [executed, setExecuted] = useState("");
  const [period, setPeriod] = useState("Noviembre 2025");
  return <div className="module-page"><PageHeading title="Consultas y reportes" description="Analiza información consolidada y ejecuta procesos de base de datos." action="Exportar reporte" eyebrow="ANÁLISIS EMPRESARIAL" /><section className="report-controls card"><label>Periodo<DashboardSelect value={period} onChange={(event) => setPeriod(event.target.value)} options={["Noviembre 2025", "Octubre 2025", "Septiembre 2025"]} /></label><label>Almacén<DashboardSelect options={["Todos los almacenes", "Central", "Norte", "Sur"]} /></label><label>Categoría<DashboardSelect options={["Todas las categorías", "Herramientas", "Seguridad"]} /></label><button>Aplicar parámetros</button></section><section className="report-summary"><article className="card"><span>Valor total</span><strong>$1,284,920</strong><small>+8.4% en {period}</small></article><article className="card"><span>Rotación promedio</span><strong>4.8x</strong><small>Objetivo: 5.2x</small></article><article className="card"><span>Cobertura</span><strong>42 días</strong><small>Dentro del objetivo</small></article></section><section className="report-workspace"><article className="card report-chart-card"><header className="card-header"><div><p>VALUACIÓN POR ALMACÉN</p><h2>Distribución del inventario</h2></div><div className="legend"><span><i className="dot blue" />Valor</span><span><i className="dot gray" />Unidades</span></div></header><div className="vertical-chart">{[["Central", 82, "$684k"], ["Norte", 61, "$378k"], ["Sur", 38, "$222k"]].map(([name, value, label]) => <div key={name}><span>{label}</span><i><em style={{ height: `${value}%` }} /></i><b>{name}</b></div>)}</div></article><aside className="card procedure-panel"><header><p>PROCEDIMIENTOS Y FUNCIONES</p><h2>Ejecución parametrizada</h2></header><label>Proceso<DashboardSelect options={["sp_generar_kardex", "sp_transferir_existencias", "fn_stock_disponible", "fn_valor_inventario"]} /></label><label>Producto<input placeholder="ID o SKU del producto" /></label><label>Almacén<DashboardSelect options={["Central", "Norte", "Sur"]} /></label><button onClick={() => setExecuted("Proceso ejecutado correctamente en 126 ms.")}>Ejecutar proceso</button>{executed && <div className="procedure-result"><i />{executed}</div>}<small>Los valores se envían como parámetros; no se concatena SQL.</small></aside></section></div>;
}

function GenericPage({ page }: { page: string }) {
  const isReport = page === "Reportes" || page === "Historial";
  const cards = isReport ? [["Valuación de inventario", "Existencias y costo por almacén", "Actualizado hoy"], ["Kardex de productos", "Entradas, salidas y saldo histórico", "Últimos 30 días"], ["Productos bajo mínimo", "Artículos que requieren reposición", "18 productos"], ["Rotación de inventario", "Indicadores de consumo y demanda", "Periodo mensual"]] : [["Productos", "428 registros", "12 actualizados hoy"], ["Categorías", "24 registros", "3 grupos principales"], ["Proveedores", "68 registros", "52 activos"], ["Almacenes", "3 registros", "Todas las ubicaciones"]];
  return <div className="module-page"><PageHeading title={page} description={isReport ? "Analiza y exporta información clave para la toma de decisiones." : "Administra la información maestra y la configuración del sistema."} action={isReport ? "Exportar reporte" : `Nuevo registro`} /><section className="catalog-grid">{cards.map(([name, detail, note], index) => <article className="card catalog-card" key={name}><span className={`catalog-icon c-${index}`}><Icon name={isReport ? "chart" : index === 3 ? "box" : "tag"} /></span><div><h3>{name}</h3><p>{detail}</p><small>{note}</small></div><button><Icon name="chevron" size={15} /></button></article>)}</section>{isReport && <section className="card report-preview"><header className="card-header"><div><p>RESUMEN MENSUAL</p><h2>Distribución de inventario</h2></div><button>Descargar CSV</button></header><div className="report-bars">{[["Central", 78], ["Norte", 64], ["Sur", 46]].map(([name, value]) => <div key={name}><span>{name}</span><i><em style={{ width: `${value}%` }} /></i><b>{value}%</b></div>)}</div></section>}</div>;
}

function Chart({ trend }: { trend: DashboardData["trend"] }) {
  const now = new Date();
  const months = Array.from({ length: 6 }, (_, index) => new Date(now.getFullYear(), now.getMonth() - 5 + index, 1));
  const key = (month: Date) => `${month.getFullYear()}-${String(month.getMonth() + 1).padStart(2, "0")}`;
  const values = months.map((month) => {
    const rows = trend.filter((row) => row.date.slice(0, 7) === key(month));
    return ["ENTRADA", "SALIDA"].map((kind) => rows.filter((row) => row.kind === kind).reduce((sum, row) => sum + Number(row.quantity), 0));
  });
  const maximum = Math.max(1, ...values.flat());
  const step = Math.max(1, Math.ceil(maximum / 4));
  const ceiling = step * 4;
  const points = (series: number) => values.map((value, index) => `${index * 152} ${235 - value[series] / ceiling * 220}`);
  const primary = points(0);
  const secondary = points(1);
  return (
    <section className="card chart-card">
      <header className="card-header">
        <div><p>ACTIVIDAD DE INVENTARIO</p><h2>Movimientos mensuales</h2></div>
        <div className="legend"><span><i className="dot blue" />Entradas</span><span><i className="dot gray" />Salidas</span></div>
      </header>
      <div className="chart">
        <div className="y-axis">{[4, 3, 2, 1, 0].map((n) => <span key={n}>{(step * n).toLocaleString("es-MX")}</span>)}</div>
        <svg viewBox="0 0 760 265" role="img" aria-label="Movimientos mensuales de inventario">
          <defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop stopColor="#2e6bdc" stopOpacity=".2" /><stop offset="1" stopColor="#2e6bdc" stopOpacity="0" /></linearGradient></defs>
          <g className="grid"><path d="M0 15H760M0 70H760M0 125H760M0 180H760M0 235H760" /></g>
          <path className="area" d={`M${primary.join(" L")} L760 235 L0 235 Z`} />
          <path className="primary-line" d={`M${primary.join(" L")}`} />
          <path className="secondary-line" d={`M${secondary.join(" L")}`} />
          {values.map(([entries, exits], index) => <circle key={key(months[index])} className="chart-point" cx={index * 152} cy={235 - entries / ceiling * 220} r="4"><title>{key(months[index])}: {entries} entradas, {exits} salidas (unidades)</title></circle>)}
        </svg>
        <div className="x-axis">{months.map((month) => <span key={key(month)}>{month.toLocaleDateString("es-MX", { month: "short", year: "2-digit" })}</span>)}</div>
      </div>
    </section>
  );
}

function Warehouses({ rows, onManage }: { rows: DashboardData["warehouses"]; onManage: () => void }) {
  const total = rows.reduce((sum, row) => sum + row.units, 0);
  const values = rows.map((row) => [row.name, `${row.units.toLocaleString("es-MX")} unidades`, total ? Math.round((row.units / total) * 100) : 0] as const);
  const occupation = values.length ? Math.max(...values.map((row) => row[2])) : 0;
  return (
    <section className="card warehouse-card">
      <header className="card-header"><div><p>DISTRIBUCIÓN DE EXISTENCIAS</p><h2>Almacenes</h2></div><button onClick={onManage}>Administrar</button></header>
      <div className="warehouse-ring" style={{ background: `conic-gradient(var(--blue) 0 ${occupation}%, #edf0f4 ${occupation}%)` }}><div><strong>{occupation}%</strong><span>mayor participación</span></div></div>
      {values.map(([name, units, value]) => <div className="warehouse" key={name}><div><strong>{name}</strong><span>{units}</span></div><b>{value}%</b><i><em style={{ width: `${value}%` }} /></i></div>)}
    </section>
  );
}

function GlobalSearch({ role, onClose, onNavigate, onProduct }: { role: Role; onClose: () => void; onNavigate: (page: string) => void; onProduct: (sku: string) => void }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const term = query.trim().toLocaleLowerCase("es-MX");
  const pages = [...roleContent[role].menu.map(([name]) => name), "Configuración"].filter((page) => !term || page.toLocaleLowerCase("es-MX").includes(term));
  useEffect(() => {
    setResults([]); setError(false);
    if (term.length < 2) { setLoading(false); return; }
    let cancelled = false;
    setLoading(true);
    const timer = window.setTimeout(() => {
      api<Product[]>(`/products?search=${encodeURIComponent(term)}`).then((items) => {
        if (!cancelled) setResults(items.filter((row, i) => items.findIndex((other) => other.id === row.id) === i).slice(0, 8));
      }).catch(() => { if (!cancelled) setError(true); }).finally(() => { if (!cancelled) setLoading(false); });
    }, 250);
    return () => { cancelled = true; window.clearTimeout(timer); };
  }, [term]);
  return <div className="search-overlay" onClick={onClose}><section className="search-dialog" role="dialog" aria-modal="true" aria-label="Búsqueda global" onClick={(e) => e.stopPropagation()} onKeyDown={(e) => { if (e.key === "Escape") onClose(); }}>
    <header><Icon name="search" size={20} /><input autoFocus aria-label="Buscar productos o módulos" placeholder="Buscar productos, SKU o módulos..." value={query} onChange={(e) => setQuery(e.target.value)} /><button aria-label="Cerrar búsqueda" onClick={onClose}>×</button></header>
    <div className="search-results">{pages.length > 0 && <><h3>Módulos</h3>{pages.map((page) => <button key={page} onClick={() => onNavigate(page)}>{page}<Icon name="chevron" size={14} /></button>)}</>}
      {term.length >= 2 && <><h3>Productos</h3>{loading ? <p role="status">Buscando en Supabase...</p> : error ? <p role="alert">No se pudo consultar el inventario.</p> : results.length ? results.map((product) => <button key={product.id} onClick={() => onProduct(product.sku)}><span>{product.name}<small>{product.sku} · {product.category}</small></span><Icon name="chevron" size={14} /></button>) : <p>Sin productos que coincidan.</p>}</>}
    </div>
  </section></div>;
}

function App() {
  const [user, setUser] = useState<SessionUser | null>(null);
  const [sessionChecked, setSessionChecked] = useState(false);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [dashboardError, setDashboardError] = useState("");
  const [dashboardLoading, setDashboardLoading] = useState(false);
  const [clientRequests, setClientRequests] = useState<MaterialRequest[] | null>(null);
  const [active, setActive] = useState("Resumen");
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [inventoryQuery, setInventoryQuery] = useState("");
  const role: Role = user?.role ?? "Administrador";
  const content = roleContent[role];
  useEffect(() => {
    const keydown = (e: KeyboardEvent) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k" && user) { e.preventDefault(); setSearchOpen(true); } };
    window.addEventListener("keydown", keydown);
    return () => window.removeEventListener("keydown", keydown);
  }, [user]);

  useEffect(() => {
    api<SessionUser>("/auth/me")
      .then((account) => {
        setUser(account);
        setActive(roleContent[account.role].menu[0][0]);
      })
      .catch(() => setUser(null))
      .finally(() => setSessionChecked(true));
  }, []);

  const refreshDashboard = async () => {
    setDashboardLoading(true);
    setDashboardError("");
    try {
      if (user?.role === "Cliente") setClientRequests(await api<MaterialRequest[]>("/requests"));
      else setDashboard(await api<DashboardData>("/dashboard"));
    }
    catch { setDashboard(null); setClientRequests(null); setDashboardError("No se pudieron consultar los indicadores. Intenta actualizar."); }
    finally { setDashboardLoading(false); }
  };
  useEffect(() => {
    if (!user) { setDashboard(null); setClientRequests(null); return; }
    if (["Resumen", "Mi jornada", "Mi resumen"].includes(active)) void refreshDashboard();
  }, [user, active]);

  if (!sessionChecked) return null;

  if (!user) {
    return <LoginScreen onLogin={(account) => { setUser(account); setActive(roleContent[account.role].menu[0][0]); }} />;
  }

  const dashboardPages = ["Resumen", "Mi jornada", "Mi resumen"];
  const inventoryPages = ["Inventario", "Existencias", "Productos"];
  const movementPages = ["Movimientos", "Entradas", "Salidas", "Transferencias"];
  const isDashboard = dashboardPages.includes(active);
  const indicators = dashboard?.indicators;
  const metrics = role === "Cliente" ? [["Mis solicitudes", clientRequests?.length ?? "—", "", "Consultadas"], ["Enviadas", clientRequests?.filter((r) => r.status === "ENVIADA").length ?? "—", "", "Pendientes"], ["Entregadas", clientRequests?.filter((r) => r.status === "ENTREGADA").length ?? "—", "", "Finalizadas"], ["Canceladas", clientRequests?.filter((r) => r.status === "CANCELADA").length ?? "—", "", "Canceladas"]] : indicators ? [
    ["Valor del inventario", new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN", maximumFractionDigits: 0 }).format(indicators.inventory_value), "Actual", "en todos los almacenes"],
    ["Unidades disponibles", indicators.available_units.toLocaleString("es-MX"), "En línea", `${dashboard?.warehouses.length ?? 0} almacenes`],
    ["Movimientos hoy", indicators.movements_today.toLocaleString("es-MX"), "Hoy", "operaciones confirmadas"],
    ["Stock crítico", indicators.low_stock.toLocaleString("es-MX"), "Atención", "requieren seguimiento"],
  ] : [["Valor del inventario", "—", "", "Sin datos"], ["Unidades disponibles", "—", "", "Sin datos"], ["Movimientos hoy", "—", "", "Sin datos"], ["Stock crítico", "—", "", "Sin datos"]];
  const stockRows = (dashboard?.low_stock ?? []).map((item) => {
    const maximum = Math.max(item.minimum, 1);
    return [
      item.name.slice(0, 2).toUpperCase(),
      item.name,
      `${item.sku} · ${item.warehouse}`,
      String(item.quantity),
      String(item.minimum),
      `${Math.min(100, Math.round((item.quantity / maximum) * 100))}%`,
    ];
  });
  const movementRows = (dashboard?.recent_movements ?? []).map((item) => [
    item.kind.slice(0, 1),
    item.concept,
    item.folio,
    `${item.kind === "SALIDA" ? "-" : "+"}${item.quantity}`,
    new Intl.DateTimeFormat("es-MX", { dateStyle: "short", timeStyle: "short" }).format(new Date(item.created_at)),
    item.kind === "ENTRADA" ? "green" : item.kind === "SALIDA" ? "orange" : "blue",
  ]);
  const logout = async () => {
    await api("/auth/logout", { method: "POST" }).catch(() => undefined);
    setUser(null);
    setDashboard(null);
  };

  return (
    <div className="app-shell">
      <Sidebar role={role} user={user} active={active} setActive={(page) => { setInventoryQuery(""); setActive(page); }} onLogout={() => void logout()} onSearch={() => setSearchOpen(true)} />
      {searchOpen && <GlobalSearch role={role} onClose={() => setSearchOpen(false)} onNavigate={(page) => { setInventoryQuery(""); setActive(page); setSearchOpen(false); }} onProduct={(sku) => { setInventoryQuery(sku); setActive(role === "Administrador" ? "Inventario" : role === "Trabajador" ? "Existencias" : "Productos"); setSearchOpen(false); }} />}
      <main>
        <header className="topbar">
          <div><p>{content.eyebrow}</p><h1>{isDashboard ? `Buenos días, ${user.name.split(" ")[0]}` : active}</h1></div>
          <div className="top-actions">
            <button className="icon-button" aria-label="Buscar" onClick={() => setSearchOpen(true)}><Icon name="search" size={18} /></button>
            <div className="notification-wrap">
              <button className="icon-button notification" aria-label="Notificaciones" onClick={() => setNotificationsOpen(!notificationsOpen)}><Icon name="bell" size={18} />{role !== "Cliente" && !!indicators?.low_stock && <i>{indicators.low_stock}</i>}</button>
              {notificationsOpen && <div className="notification-panel"><header><div><strong>Alertas de inventario</strong><span>{role === "Cliente" ? "Sin alertas disponibles" : indicators ? `${indicators.low_stock} existencias bajo mínimo` : "Sin datos"}</span></div><button onClick={() => setNotificationsOpen(false)}>×</button></header>{role !== "Cliente" && dashboard?.low_stock.map((item) => <article key={`${item.sku}-${item.warehouse}`}><i className="alert-dot amber" /><div><strong>Stock bajo</strong><p>{item.name} · {item.warehouse}</p><span>{item.quantity} de {item.minimum} unidades mínimas</span></div></article>)}</div>}
            </div>
            <button className="create-button" onClick={() => setActive(role === "Cliente" ? "Solicitudes" : "Movimientos")}><Icon name="plus" size={17} /> {role === "Cliente" ? "Nueva solicitud" : "Nuevo movimiento"}</button>
          </div>
        </header>

        {isDashboard && <>
          <div className="card-header" style={{ marginBottom: 10 }}><span role="status">{dashboardLoading ? "Actualizando indicadores…" : dashboardError || "Indicadores de Supabase"}</span><button onClick={() => void refreshDashboard()} disabled={dashboardLoading}>Actualizar indicadores</button></div>
          <section className="metrics">
            {metrics.map(([label, value, trend, note], index) => (
              <article key={label} className="metric">
                <div className={`metric-mark mark-${index}`} />
                <p>{label}</p><h2>{value}</h2><span className={index === 3 ? "warning" : ""}>{trend}</span><small>{note}</small>
              </article>
            ))}
          </section>
          {role === "Cliente" ? clientRequests && <ClientOverview onNavigate={setActive} requests={clientRequests} /> : <>{dashboard && <section className="main-grid"><Chart trend={dashboard.trend} /><Warehouses rows={dashboard.warehouses} onManage={() => setActive(role === "Administrador" ? "Catálogos" : "Existencias")} /></section>}
          <section className="bottom-grid">
            <article className="card list-card">
              <header className="card-header"><div><p>ALERTAS</p><h2>Stock bajo</h2></div><button onClick={() => setActive(role === "Trabajador" ? "Existencias" : "Inventario")}>Ver catálogo <Icon name="chevron" size={13} /></button></header>
              {stockRows.map(([initials, name, sku, amount, max, width], index) => (
                <div className="stock-row" key={name}>
                  <span className={`product-icon p-${index}`}>{initials}</span><div className="item-copy"><strong>{name}</strong><small>{sku}</small></div>
                  <div className="stock-progress"><b>{amount} / {max}</b><i><em style={{ width }} /></i></div>
                  <button>Reabastecer</button>
                </div>
              ))}
            </article>
            <article className="card list-card">
              <header className="card-header"><div><p>ÚLTIMOS REGISTROS</p><h2>Movimientos recientes</h2></div><button onClick={() => setActive(role === "Trabajador" ? "Entradas" : "Movimientos")}>Ver todos <Icon name="chevron" size={13} /></button></header>
              {movementRows.map(([letter, name, folio, amount, time, tone]) => (
                <div className="movement-row" key={folio}>
                  <span className={`movement-icon ${tone}`}>{letter}</span><div className="item-copy"><strong>{name}</strong><small>{folio}</small></div>
                  <div className="movement-amount"><b>{amount}</b><small>{time}</small></div>
                </div>
              ))}
            </article>
          </section>
          </>}
        </>}
        {inventoryPages.includes(active) && <InventoryPage key={`${active}-${inventoryQuery}`} role={role} initialQuery={inventoryQuery} />}
        {movementPages.includes(active) && <MovementsPage key={active} title={active} />}
        {active === "Solicitudes" && <RequestsPage />}
        {active === "Historial" && <ClientHistoryPage />}
        {active === "Mi perfil" && <ProfilePage />}
        {active === "Incidencias" && <IncidentsPage />}
        {active === "Configuración" && <SettingsPage role={role} />}
        {active === "Catálogos" && <CatalogManagementPage />}
        {active === "Transacciones" && <TransactionsPage />}
        {active === "Reportes" && <ReportsPage />}
        {active === "Usuarios" && <UsersPage />}
        {active === "Auditoría" && <AuditPage />}
        {!isDashboard && !inventoryPages.includes(active) && !movementPages.includes(active) && !["Solicitudes", "Historial", "Mi perfil", "Incidencias", "Configuración", "Catálogos", "Transacciones", "Reportes", "Usuarios", "Auditoría"].includes(active) && <GenericPage page={active} />}
      </main>
    </div>
  );
}

export default App;
