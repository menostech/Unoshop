"use server";

import { redirect } from "next/navigation";
import { revalidatePath } from "next/cache";
import { serverApi, getServerToken } from "@/lib/server-api";

async function requireToken(): Promise<string> {
  const token = await getServerToken();
  if (!token) redirect("/login");
  return token;
}

export async function transitionOrder(
  orderId: string,
  status: string,
  _formData?: string | FormData
): Promise<void> {
  const token = await requireToken();
  try {
    await serverApi(`/api/admin/orders/${orderId}/transition`, {
      method: "POST",
      token,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
  } catch {
    throw new Error("Failed to update order");
  }
  revalidatePath("/admin/orders");
}

export async function setUserRole(
  userId: string | number,
  role: string,
  _formData?: string | FormData
): Promise<void> {
  const token = await requireToken();
  try {
    await serverApi(`/api/admin/users/${userId}/role`, {
      method: "POST",
      token,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role }),
    });
  } catch {
    throw new Error("Failed to update user role");
  }
  revalidatePath("/admin/users");
}

export async function togglePublish(
  productId: string | number,
  published: boolean,
  _formData?: string | FormData
): Promise<void> {
  const token = await requireToken();
  try {
    await serverApi(`/api/admin/products/${productId}/publish`, {
      method: "POST",
      token,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ published }),
    });
  } catch {
    throw new Error("Failed to update product");
  }
  revalidatePath("/admin/products");
  revalidatePath("/admin/store");
}
