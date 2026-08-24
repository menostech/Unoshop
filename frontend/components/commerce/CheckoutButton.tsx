"use client";

import { placeOrderAndPay } from "@/app/commerce/actions";

export default function CheckoutButton() {
  return (
    <form action={placeOrderAndPay}>
      <button type="submit">Checkout</button>
    </form>
  );
}
