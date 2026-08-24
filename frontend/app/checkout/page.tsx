import { redirect } from "next/navigation";
import { serverApi, getServerToken } from "@/lib/server-api";
import { formatPrice, type CartOut } from "@/lib/commerce";
import CheckoutButton from "@/components/commerce/CheckoutButton";

export default async function CheckoutPage() {
  const token = await getServerToken();
  if (!token) redirect("/login");
  let cart: CartOut;
  try {
    cart = await serverApi<CartOut>("/api/cart/", { token });
  } catch {
    redirect("/login");
  }

  if (!cart.items.length) {
    return (
      <main className="checkout">
        <p>
          Your cart is empty. <a href="/catalog">Browse products</a>.
        </p>
      </main>
    );
  }

  return (
    <main className="checkout">
      <h1>Checkout</h1>
      <ul>
        {cart.items.map((item) => (
          <li key={item.id}>
            {item.name} × {item.quantity} — {formatPrice(item.subtotal)}
          </li>
        ))}
      </ul>
      <p className="cart-total">Total: {formatPrice(cart.total)}</p>
      <CheckoutButton />
    </main>
  );
}
