import type { Cart, CmsPage, Paginated, Product } from "../types";

export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
let csrfToken = "";

export class ApiError extends Error {
  status: number;
  details: unknown;

  constructor(message: string, status: number, details?: unknown) {
    super(message);
    this.status = status;
    this.details = details;
  }
}

async function ensureCsrf(): Promise<string> {
  if (csrfToken) return csrfToken;
  const response = await fetch(`${API_BASE_URL}/api/auth/csrf`, { credentials: "include" });
  const data = (await response.json()) as { csrfToken: string };
  csrfToken = data.csrfToken;
  return csrfToken;
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers);
  if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
    headers.set("X-CSRFToken", await ensureCsrf());
  }
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
    credentials: "include",
  });
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const error = data?.error;
    throw new ApiError(error?.message || "요청을 처리하지 못했습니다.", response.status, error?.details || data);
  }
  return data as T;
}

export const catalogApi = {
  products: (query = "") => api<Paginated<Product>>(`/api/catalog/products${query ? `?${query}` : ""}`),
  product: (slug: string) => api<Product>(`/api/catalog/products/${slug}`),
  categories: () => api<import("../types").Category[]>("/api/catalog/categories"),
};

export const cmsApi = {
  page: (slug: string) => api<CmsPage>(`/api/cms/pages/${slug}`),
};

export const cartApi = {
  get: () => api<Cart>("/api/cart"),
  add: (variantId: number, quantity = 1) =>
    api<Cart>("/api/cart/items", { method: "POST", body: JSON.stringify({ variant_id: variantId, quantity }) }),
  update: (itemId: number, quantity: number) =>
    api<Cart>(`/api/cart/items/${itemId}`, { method: "PATCH", body: JSON.stringify({ quantity }) }),
  remove: (itemId: number) => api<Cart>(`/api/cart/items/${itemId}`, { method: "DELETE" }),
};

export const money = (value: number) => `${new Intl.NumberFormat("ko-KR").format(value)}원`;

