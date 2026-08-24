import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import MaterialSwitcher from "@/components/viewer/MaterialSwitcher";

const options = [
  { id: "mat1", name: "Oak" },
  { id: "mat2", name: "Walnut" },
];

describe("MaterialSwitcher", () => {
  it("renders one radio option per material", () => {
    render(<MaterialSwitcher materials={options} selectedId="mat1" onSelect={() => {}} />);
    expect(screen.getByRole("radio", { name: "Oak" })).toBeInTheDocument();
    expect(screen.getByRole("radio", { name: "Walnut" })).toBeInTheDocument();
  });

  it("marks the active option with aria-checked and active class", () => {
    render(<MaterialSwitcher materials={options} selectedId="mat2" onSelect={() => {}} />);
    const active = screen.getByRole("radio", { name: "Walnut" });
    expect(active).toHaveAttribute("aria-checked", "true");
    expect(active.className).toContain("active");
    const inactive = screen.getByRole("radio", { name: "Oak" });
    expect(inactive).toHaveAttribute("aria-checked", "false");
  });

  it("calls onSelect with the clicked material id", () => {
    const onSelect = vi.fn();
    render(<MaterialSwitcher materials={options} selectedId="mat1" onSelect={onSelect} />);
    fireEvent.click(screen.getByRole("radio", { name: "Walnut" }));
    expect(onSelect).toHaveBeenCalledWith("mat2");
  });

  it("renders nothing when there are no materials", () => {
    const { container } = render(
      <MaterialSwitcher materials={[]} selectedId={null} onSelect={() => {}} />
    );
    expect(container).toBeEmptyDOMElement();
  });
});
