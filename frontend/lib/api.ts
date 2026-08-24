const CLIENT_API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const ADMIN_TOKEN = process.env.NEXT_PUBLIC_ADMIN_API_TOKEN ?? "";

export type ModelOut = {
  id: string;
  name: string;
  description: string;
  tags: string[];
  file_path: string;
  original_filename: string;
  asset_url: string;
  created_at: string;
  updated_at: string;
};

export type MaterialOut = {
  id: string;
  name: string;
  description: string;
  tags: string[];
  texture_map: Record<string, string>;
  file_path: string;
  original_filename: string;
  asset_url: string;
  created_at: string;
  updated_at: string;
};

export type BindingOut = {
  product_id: string;
  model_id: string;
  material_ids: string[];
};

export type AuthUser = {
  id: string;
  email: string;
  role: string;
};

export type ProductOut = {
  id: string;
  name: string;
  description: string;
  price: string;
  stock: number;
  published: boolean;
  created_at: string;
  updated_at: string;
  binding: BindingOut | null;
};

async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const isFormData = init.body instanceof FormData;
  const res = await fetch(`${CLIENT_API_BASE}${path}`, {
    ...init,
    headers: {
      ...(isFormData ? {} : { "Content-Type": "application/json" }),
      Authorization: `Bearer ${ADMIN_TOKEN}`,
      ...init.headers,
    },
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      // non-JSON error body; keep statusText
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const assetUrl = (assetPath: string) => `${CLIENT_API_BASE}${assetPath}`;

export function listModels(): Promise<ModelOut[]> {
  return api("/api/admin/models");
}

export function createModel(
  file: File,
  name: string,
  description: string,
  tags: string[]
): Promise<ModelOut> {
  const form = new FormData();
  form.append("file", file);
  form.append("name", name);
  form.append("description", description);
  form.append("tags", JSON.stringify(tags));
  return api("/api/admin/models", { method: "POST", body: form });
}

export function updateModel(
  id: string,
  patch: { name?: string; description?: string; tags?: string[] }
): Promise<ModelOut> {
  return api(`/api/admin/models/${id}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export function deleteModel(id: string): Promise<void> {
  return api(`/api/admin/models/${id}`, { method: "DELETE" });
}

export function listMaterials(): Promise<MaterialOut[]> {
  return api("/api/admin/materials");
}

export function createMaterial(
  file: File,
  name: string,
  description: string,
  tags: string[]
): Promise<MaterialOut> {
  const form = new FormData();
  form.append("file", file);
  form.append("name", name);
  form.append("description", description);
  form.append("tags", JSON.stringify(tags));
  return api("/api/admin/materials", { method: "POST", body: form });
}

export function updateMaterial(
  id: string,
  patch: { name?: string; description?: string; tags?: string[] }
): Promise<MaterialOut> {
  return api(`/api/admin/materials/${id}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export function deleteMaterial(id: string): Promise<void> {
  return api(`/api/admin/materials/${id}`, { method: "DELETE" });
}

export function listProducts(): Promise<ProductOut[]> {
  return api("/api/admin/products");
}

export function createProduct(name: string): Promise<ProductOut> {
  return api("/api/admin/products", { method: "POST", body: JSON.stringify({ name }) });
}

export function saveBinding(
  productId: string,
  modelId: string,
  materialIds: string[]
): Promise<BindingOut> {
  return api(`/api/admin/products/${productId}/binding`, {
    method: "PUT",
    body: JSON.stringify({ model_id: modelId, material_ids: materialIds }),
  });
}

// ---- Public product detail (NO admin token) ----

export type ProductDetailModel = {
  id: string;
  name: string;
  asset_url: string;
};

export type ProductDetailMaterial = {
  id: string;
  name: string;
  asset_url: string;
};

export type ProductDetailOut = {
  id: string;
  name: string;
  model: ProductDetailModel | null;
  materials: ProductDetailMaterial[];
};

export async function fetchProduct(id: string): Promise<ProductDetailOut> {
  const base = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
  const res = await fetch(`${base}/api/products/${encodeURIComponent(id)}`);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      // non-JSON error body; keep statusText
    }
    throw new Error(detail);
  }
  return res.json() as Promise<ProductDetailOut>;
}