"use server";

import { redirect } from "next/navigation";
import { revalidatePath } from "next/cache";
import { serverApi, getServerToken } from "@/lib/server-api";

async function requireToken(): Promise<string> {
  const token = await getServerToken();
  if (!token) redirect("/login");
  return token;
}

export async function addToCart(
  productId: string,
  quantity?: number | FormData
): Promise<void> {
  const token = await requireToken();
  const qty = typeof quantity === "number" ? quantity : 1;
  try {
    await serverApi("/api/cart/items", {
      method: "POST",
      token,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId, quantity: qty }),
    });
  } catch {
    throw new Error("Insufficient stock");
  }
  revalidatePath("/cart");
}

export async function updateCartItem(
  itemId: string,
  quantity?: number | FormData
): Promise<void> {
  const token = await requireToken();
  const qty =
    typeof quantity === "number"
      ? quantity
      : Number((quantity as FormData).get("quantity"));
  if (!Number.isFinite(qty) || qty < 1) return;
  try {
    await serverApi(`/api/cart/items/${itemId}`, {
      method: "PATCH",
      token,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ quantity: qty }),
    });
  } catch {
    throw new Error("Insufficient stock");
  }
  revalidatePath("/cart");
}

export async function removeCartItem(itemId: string): Promise<void> {
  const token = await requireToken();
  await serverApi(`/api/cart/items/${itemId}`, {
    method: "DELETE",
    token,
  });
  revalidatePath("/cart");
}

export async function placeOrderAndPay(): Promise<void> {
  const token = await requireToken();
  let checkout: { id: string };
  try {
    checkout = await serverApi<{ id: string }>("/api/orders/checkout", {
      method: "POST",
      token,
    });
    await serverApi(`/api/orders/${checkout.id}/pay`, {
      method: "POST",
      token,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ simulate: true }),
    });
  } catch {
    throw new Error("Insufficient stock");
  }
  revalidatePath("/orders");
  redirect(`/orders/${checkout.id}`);
}
