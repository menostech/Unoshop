import { redirect } from "next/navigation";
import { serverApi, getServerToken } from "@/lib/server-api";
import { formatPrice, type OrderOut } from "@/lib/commerce";

export default async function OrdersPage() {
  const token = await getServerToken();
  if (!token) redirect("/login");
  let orders: OrderOut[] = [];
  try {
    orders = await serverApi<OrderOut[]>("/api/orders/", { token });
  } catch {
    redirect("/login");
  }

  return (
    <main className="orders">
      <h1>Your orders</h1>
      {orders.length === 0 ? (
        <p>No orders yet</p>
      ) : (
        <ul>
          {orders.map((order) => (
            <li key={order.id}>
              <a href={`/orders/${order.id}`}>
                <code>{order.id.slice(0, 8)}</code>
              </a>{" "}
              <span className="order-status">{order.status}</span> —{" "}
              {formatPrice(order.total)} · {order.items.length} item(s) ·{" "}
              {new Date(order.created_at).toLocaleString()}
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
