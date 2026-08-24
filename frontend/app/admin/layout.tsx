import Link from "next/link";

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div>
      <nav>
        <Link href="/admin/orders">Orders</Link>
        <Link href="/admin/users">Users</Link>
        <Link href="/admin/products">Products</Link>
        <Link href="/admin/store">Store</Link>
        <Link href="/admin/models">Models</Link>
        <Link href="/admin/materials">Materials</Link>
      </nav>
      <main>{children}</main>
    </div>
  );
}