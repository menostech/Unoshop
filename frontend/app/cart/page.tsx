import { redirect } from "next/navigation";
import { serverApi, getServerToken } from "@/lib/server-api";
import { type CartOut } from "@/lib/commerce";
import CartView from "@/components/commerce/CartView";

export default async function CartPage() {
  const token = await getServerToken();
  if (!token) redirect("/login");
  let cart: CartOut;
  try {
    cart = await serverApi<CartOut>("/api/cart/", { token });
  } catch {
    redirect("/login");
  }
  return (
    <main className="cart">
      <h1>Your cart</h1>
      <CartView cart={cart} />
    </main>
  );
}
