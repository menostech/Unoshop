"use client";

import { formatPrice, type CartOut } from "@/lib/commerce";
import { updateCartItem, removeCartItem } from "@/app/commerce/actions";
import CheckoutButton from "@/components/commerce/CheckoutButton";

export default function CartView({ cart }: { cart: CartOut }) {
  if (!cart.items.length) {
    return (
      <p>
        Your cart is empty. <a href="/catalog">Browse products</a>.
      </p>
    );
  }

  return (
    <div className="cart-view">
      <ul>
        {cart.items.map((item) => (
          <li key={item.id} className="cart-item">
            <span className="cart-item-name">{item.name}</span>
            <form
              className="cart-qty"
              action={async (formData: FormData) => {
                await updateCartItem(item.id, formData);
              }}
            >
              <label htmlFor={`qty-${item.id}`}>Qty</label>
              <input
                id={`qty-${item.id}`}
                type="number"
                name="quantity"
                min={1}
                defaultValue={item.quantity}
              />
              <button type="submit">Update</button>
            </form>
            <span className="cart-item-subtotal">{formatPrice(item.subtotal)}</span>
            <form
              action={async () => {
                await removeCartItem(item.id);
              }}
            >
              <button type="submit">Remove</button>
            </form>
          </li>
        ))}
      </ul>
      <p className="cart-total">Total: {formatPrice(cart.total)}</p>
      <CheckoutButton />
    </div>
  );
}
