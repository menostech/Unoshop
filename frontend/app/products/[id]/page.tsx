import ProductViewer from "@/components/viewer/ProductViewer";

export default async function ProductDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return (
    <main className="product-detail">
      <ProductViewer productId={id} />
    </main>
  );
}
