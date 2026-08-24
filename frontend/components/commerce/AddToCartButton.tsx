"use client";

import { useState } from "react";
import { addToCart } from "@/app/commerce/actions";

export default function AddToCartButton({
  productId,
  disabled,
}: {
  productId: string;
  disabled?: boolean;
}) {
  const [pending, setPending] = useState(false);
  return (
    <form
      action={async () => {
        setPending(true);
        try {
          await addToCart(productId);
        } finally {
          setPending(false);
        }
      }}
    >
      <button type="submit" disabled={disabled || pending}>
        {pending ? "Adding…" : "Add to cart"}
      </button>
    </form>
  );
}
