import { describe, it, expect } from "vitest";
import { formatPrice, cartTotal } from "@/lib/commerce";

describe("formatPrice", () => {
  it("formats a two-decimal string with a dollar sign", () => {
    expect(formatPrice("10.00")).toBe("$10.00");
  });

  it("formats zero", () => {
    expect(formatPrice("0")).toBe("$0.00");
  });

  it("pads a single-decimal string to two decimals", () => {
    expect(formatPrice("1234.5")).toBe("$1234.50");
  });
});

describe("cartTotal", () => {
  it("sums quantity * price across items", () => {
    expect(
      cartTotal([
        { quantity: 2, price: "10.00" },
        { quantity: 1, price: "5.50" },
      ]),
    ).toBe(25.5);
  });

  it("returns 0 for an empty cart", () => {
    expect(cartTotal([])).toBe(0);
  });

  it("accepts numeric prices", () => {
    expect(
      cartTotal([
        { quantity: 3, price: 4 },
        { quantity: 1, price: "2.50" },
      ]),
    ).toBe(14.5);
  });
});
