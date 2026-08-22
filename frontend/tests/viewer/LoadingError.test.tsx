import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import LoadingError from "@/components/viewer/LoadingError";

describe("LoadingError", () => {
  it("renders an error panel with role alert", () => {
    render(<LoadingError variant="error" message="Failed to load 3D model" />);
    const el = screen.getByRole("alert");
    expect(el).toHaveTextContent("Failed to load 3D model");
    expect(el.className).toContain("viewer-error");
  });

  it("renders an empty panel with status role", () => {
    render(<LoadingError variant="empty" message="No 3D model for this product" />);
    const el = screen.getByRole("status");
    expect(el).toHaveTextContent("No 3D model for this product");
    expect(el.className).toContain("viewer-empty");
  });
});
