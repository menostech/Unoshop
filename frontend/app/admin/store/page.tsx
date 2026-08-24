import { redirect } from "next/navigation";
import { getServerToken, serverApi } from "@/lib/server-api";
import { formatPrice, type ProductSummary } from "@/lib/commerce";
import { togglePublish } from "@/app/admin/actions";

export default async function StorePage() {
  const token = await getServerToken();
  if (!token) redirect("/login");

  const me = await serverApi<{ id: string; email: string; role: string }>(
    "/api/auth/me",
    { token }
  );
  if (me.role !== "admin") redirect("/");

  const products = await serverApi<ProductSummary[]>(
    "/api/admin/commerce-products",
    { token }
  );

  return (
    <div>
      <h1>Store</h1>
      {products.length === 0 ? (
        <p>No products</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Price</th>
              <th>Stock</th>
              <th>Published</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {products.map((p) => (
              <tr key={p.id}>
                <td>{p.id.slice(0, 8)}</td>
                <td>{p.name}</td>
                <td>{formatPrice(p.price)}</td>
                <td>{p.stock}</td>
                <td>{p.published ? "Yes" : "No"}</td>
                <td>
                  <form action={togglePublish.bind(null, p.id, !p.published)}>
                    <button type="submit">
                      {p.published ? "Unpublish" : "Publish"}
                    </button>
                  </form>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
