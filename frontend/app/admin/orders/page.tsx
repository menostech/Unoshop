import { redirect } from "next/navigation";
import { type AuthUser } from "@/lib/api";
import { serverApi, getServerToken } from "@/lib/server-api";
import { formatPrice } from "@/lib/commerce";
import { transitionOrder } from "../actions";

type AdminOrder = {
  id: string;
  user_id: string;
  status: string;
  total: string;
  created_at: string;
};

const VALID_TRANSITIONS: Record<string, string[]> = {
  pending: ["shipped", "cancelled"],
  paid: ["shipped", "cancelled"],
  shipped: ["completed"],
};

export default async function AdminOrdersPage() {
  const token = await getServerToken();
  if (!token) redirect("/login");
  const me = await serverApi<AuthUser>("/api/auth/me", { token });
  if (me.role !== "admin") redirect("/");

  let orders: AdminOrder[] = [];
  try {
    orders = await serverApi<AdminOrder[]>("/api/admin/orders", { token });
  } catch {
    orders = [];
  }

  return (
    <div>
      <h1>Orders</h1>
      {orders.length === 0 ? (
        <p>No orders.</p>
      ) : (
        <table className="list">
          <thead>
            <tr>
              <th>ID</th>
              <th>User</th>
              <th>Status</th>
              <th>Total</th>
              <th>Created</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((o) => {
              const actions = VALID_TRANSITIONS[o.status] ?? [];
              return (
                <tr key={o.id}>
                  <td>{o.id.slice(0, 8)}</td>
                  <td>{o.user_id.slice(0, 8)}</td>
                  <td>{o.status}</td>
                  <td>{formatPrice(o.total)}</td>
                  <td>{new Date(o.created_at).toLocaleString()}</td>
                  <td>
                    {actions.map((a) => (
                      <form key={a} action={async () => { await transitionOrder(o.id, a); }}>
                        <button type="submit">{a}</button>
                      </form>
                    ))}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
