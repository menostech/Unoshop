import Link from "next/link";

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div>
      <nav>
        <Link href="/admin/models">Models</Link>
        <Link href="/admin/materials">Materials</Link>
        <Link href="/admin/products">Products</Link>
      </nav>
      <main>{children}</main>
    </div>
  );
}