export type SessionUser = {
  id: number;
  name: string;
  role: "Administrador" | "Trabajador" | "Cliente";
};

export type Product = {
  id: number;
  sku: string;
  name: string;
  category: string;
  warehouse: string;
  quantity: number;
  unit: string;
  unit_cost: number;
  status: string;
};

export type ProductEdit = {
  id: number;
  sku: string;
  name: string;
  category_id: number;
  unit: string;
  unit_cost: number;
  minimum_stock: number;
};

export type ProductEditData = {
  product: ProductEdit;
  categories: { id: number; name: string }[];
};

export type Movement = {
  kind: string;
  folio: string;
  concept: string;
  warehouse: string;
  quantity: number;
  owner: string;
  created_at: string;
};

export type DashboardData = {
  indicators: {
    inventory_value: number;
    available_units: number;
    low_stock: number;
    movements_today: number;
  };
  warehouses: { name: string; units: number; value: number }[];
  trend: { date: string; kind: string; quantity: number }[];
  low_stock: {
    name: string;
    sku: string;
    warehouse: string;
    quantity: number;
    minimum: number;
  }[];
  recent_movements: {
    kind: string;
    folio: string;
    concept: string;
    quantity: number;
    created_at: string;
  }[];
};

export type MaterialRequest = {
  id: number;
  folio: string;
  status: string;
  created_at: string;
  updated_at: string;
  warehouse: string;
  items: number;
  quantity: number;
};

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

export async function api<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const response = await fetch(`/api${path}`, {
    credentials: "same-origin",
    ...init,
    headers: {
      ...(init.body ? { "Content-Type": "application/json" } : {}),
      ...init.headers,
    },
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new ApiError(
      payload?.detail || "No fue posible completar la operación.",
      response.status,
    );
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
