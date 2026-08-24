import { redirect } from "next/navigation";
import { serverApi, getServerToken } from "@/lib/server-api";
import { formatPrice, type OrderOut } from "@/lib/commerce";

export default async function OrderPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const token = await getServerToken();
  if (!token) redirect("/login");
  let order: OrderOut;
  try {
    order = await serverApi<OrderOut>(`/api/orders/${id}`, { token });
  } catch {
    redirect("/login");
  }

  return (
    <main className="order">
      <h1>
        Order <code>{order.id.slice(0, 8)}</code>
      </h1>
      <p className="order-status">Status: {order.status}</p>
      <ul>
        {order.items.map((item, idx) => (
          <li key={idx}>
            {item.product_id} × {item.quantity} — {formatPrice(item.subtotal)}
          </li>
        ))}
      </ul>
      <p className="cart-total">Total: {formatPrice(order.total)}</p>
    </main>
  );
}
