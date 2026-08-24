import { cookies } from "next/headers";

// Server-only backend base (no NEXT_PUBLIC_ prefix). Read exclusively in
// Route Handlers / Server Components / Server Actions. Defaults to localhost:8000.
export const API_BASE = process.env.BACKEND_URL ?? "http://localhost:8000";

export async function serverApi<T = any>(
  path: string,
  init?: RequestInit & { token?: string }
): Promise<T> {
  const { token, ...rest } = init ?? {};
  const headers = new Headers(rest.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const res = await fetch(`${API_BASE}${path}`, {
    ...rest,
    headers,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      // non-JSON error body; keep statusText
    }
    const err = new Error(detail);
    (err as Error & { status?: number }).status = res.status;
    throw err;
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export async function getServerToken(): Promise<string | undefined> {
  const store = await cookies();
  return store.get("token")?.value;
}
