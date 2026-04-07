const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function getToken(): string | null {
  return localStorage.getItem("token");
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(`${API_URL}${path}`, {
    headers,
    ...options,
  });
  if (res.status === 401) {
    localStorage.removeItem("token");
    window.location.href = "/login";
    throw new Error("Sesión expirada");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Error del servidor" }));
    throw new Error(err.detail || `Error ${res.status}`);
  }
  return res.json();
}

export const api = {
  // Dashboard
  getStats: () => request<DashboardStats>("/api/dashboard/stats"),
  getLowStock: () => request<LowStockProduct[]>("/api/dashboard/low-stock"),
  getRecentMovements: () => request<RecentMovement[]>("/api/dashboard/recent-movements"),

  // Categories
  getCategories: () => request<Category[]>("/api/categories"),
  createCategory: (data: CategoryInput) =>
    request<Category>("/api/categories", { method: "POST", body: JSON.stringify(data) }),
  updateCategory: (id: number, data: CategoryInput) =>
    request<Category>(`/api/categories/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteCategory: (id: number) =>
    request<void>(`/api/categories/${id}`, { method: "DELETE" }),

  // Suppliers
  getSuppliers: () => request<Supplier[]>("/api/suppliers"),
  createSupplier: (data: SupplierInput) =>
    request<Supplier>("/api/suppliers", { method: "POST", body: JSON.stringify(data) }),
  updateSupplier: (id: number, data: SupplierInput) =>
    request<Supplier>(`/api/suppliers/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteSupplier: (id: number) =>
    request<void>(`/api/suppliers/${id}`, { method: "DELETE" }),

  // Products
  getProducts: (params?: ProductFilters) => {
    const query = new URLSearchParams();
    if (params?.search) query.set("search", params.search);
    if (params?.category_id) query.set("category_id", String(params.category_id));
    if (params?.supplier_id) query.set("supplier_id", String(params.supplier_id));
    if (params?.low_stock) query.set("low_stock", "true");
    const qs = query.toString();
    return request<Product[]>(`/api/products${qs ? `?${qs}` : ""}`);
  },
  createProduct: (data: ProductInput) =>
    request<Product>("/api/products", { method: "POST", body: JSON.stringify(data) }),
  updateProduct: (id: number, data: Partial<ProductInput>) =>
    request<Product>(`/api/products/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteProduct: (id: number) =>
    request<void>(`/api/products/${id}`, { method: "DELETE" }),

  // Movements
  getMovements: (params?: MovementFilters) => {
    const query = new URLSearchParams();
    if (params?.product_id) query.set("product_id", String(params.product_id));
    if (params?.movement_type) query.set("movement_type", params.movement_type);
    const qs = query.toString();
    return request<Movement[]>(`/api/movements${qs ? `?${qs}` : ""}`);
  },
  createMovement: (data: MovementInput) =>
    request<Movement>("/api/movements", { method: "POST", body: JSON.stringify(data) }),

  // Users (admin only)
  getUsers: () => request<UserInfo[]>("/api/auth/users"),
  createUser: (data: UserCreateInput) =>
    request<UserInfo>("/api/auth/users", { method: "POST", body: JSON.stringify(data) }),
  deleteUser: (id: number) =>
    request<void>(`/api/auth/users/${id}`, { method: "DELETE" }),
};

// Types
export interface DashboardStats {
  total_products: number;
  total_categories: number;
  total_suppliers: number;
  total_stock_value: number;
  low_stock_count: number;
  total_movements_today: number;
}

export interface LowStockProduct {
  id: number;
  name: string;
  sku: string;
  stock: number;
  min_stock: number;
}

export interface RecentMovement {
  id: number;
  product_name: string;
  movement_type: string;
  quantity: number;
  created_at: string;
}

export interface Category {
  id: number;
  name: string;
  description: string | null;
  created_at: string | null;
  updated_at: string | null;
  product_count: number;
}

export interface CategoryInput {
  name: string;
  description?: string;
}

export interface Supplier {
  id: number;
  name: string;
  contact: string | null;
  email: string | null;
  phone: string | null;
  address: string | null;
  created_at: string | null;
  updated_at: string | null;
  product_count: number;
}

export interface SupplierInput {
  name: string;
  contact?: string;
  email?: string;
  phone?: string;
  address?: string;
}

export interface Product {
  id: number;
  name: string;
  sku: string;
  description: string | null;
  price: number;
  cost: number;
  stock: number;
  min_stock: number;
  category_id: number | null;
  supplier_id: number | null;
  created_at: string | null;
  updated_at: string | null;
  category_name: string | null;
  supplier_name: string | null;
}

export interface ProductInput {
  name: string;
  sku: string;
  description?: string;
  price: number;
  cost: number;
  stock: number;
  min_stock: number;
  category_id?: number | null;
  supplier_id?: number | null;
}

export interface ProductFilters {
  search?: string;
  category_id?: number;
  supplier_id?: number;
  low_stock?: boolean;
}

export interface Movement {
  id: number;
  product_id: number;
  movement_type: string;
  quantity: number;
  notes: string | null;
  created_at: string | null;
  product_name: string;
}

export interface MovementInput {
  product_id: number;
  movement_type: string;
  quantity: number;
  notes?: string;
}

export interface MovementFilters {
  product_id?: number;
  movement_type?: string;
}

export interface UserInfo {
  id: number;
  username: string;
  full_name: string;
  is_admin: boolean;
  created_at: string | null;
}

export interface UserCreateInput {
  username: string;
  full_name: string;
  password: string;
  is_admin: boolean;
}
