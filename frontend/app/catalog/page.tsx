import { serverApi } from "@/lib/server-api";
import { formatPrice, type ProductSummary } from "@/lib/commerce";
import AddToCartButton from "@/components/commerce/AddToCartButton";

export default async function CatalogPage() {
  let products: ProductSummary[] = [];
  try {
    products = await serverApi<ProductSummary[]>("/api/products/");
  } catch {
    products = [];
  }
  const published = products.filter((p) => p.published);

  return (
    <main className="catalog">
      <h1>Catalog</h1>
      {published.length === 0 ? (
        <p>No products yet</p>
      ) : (
        <div className="product-grid">
          {published.map((product) => (
            <div key={product.id} className="product-card">
              <h2>{product.name}</h2>
              <p className="product-price">{formatPrice(product.price)}</p>
              <a href={`/products/${product.id}`}>View</a>
              <AddToCartButton productId={product.id} disabled={product.stock < 1} />
            </div>
          ))}
        </div>
      )}
    </main>
  );
}
