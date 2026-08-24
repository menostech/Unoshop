export interface ProductSummary {
  id: string;
  name: string;
  price: string;
  stock: number;
  published: boolean;
}

export interface CartItem {
  id: string;
  product_id: string;
  quantity: number;
  name: string;
  price: string;
  subtotal: string;
}

export interface CartOut {
  items: CartItem[];
  total: string;
}

export interface OrderItem {
  product_id: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
}

export interface OrderOut {
  id: string;
  status: string;
  total: string;
  created_at: string;
  items: OrderItem[];
}

export function formatPrice(value: string | number): string {
  const n = typeof value === "number" ? value : parseFloat(value);
  return "$" + (Number.isFinite(n) ? n : 0).toFixed(2);
}

export function cartTotal(
  items: { quantity: number; price: string | number }[],
): number {
  const sum = items.reduce(
    (acc, item) => acc + item.quantity * parseFloat(String(item.price)),
    0,
  );
  return Math.round(sum * 100) / 100;
}
