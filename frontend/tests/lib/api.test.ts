import { afterEach, describe, expect, it, vi } from "vitest";
import { fetchProduct, type ProductDetailOut } from "@/lib/api";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("fetchProduct", () => {
  it("fetches the public product endpoint without an admin token", async () => {
    const sample: ProductDetailOut = {
      id: "p1",
      name: "Chair",
      model: { id: "m1", name: "Chair GLB", asset_url: "/api/assets/models/m1" },
      materials: [
        { id: "mat1", name: "Oak", asset_url: "/api/assets/materials/mat1" },
      ],
    };
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => sample,
    } as Response);
    vi.stubGlobal("fetch", fetchMock);

    const result = await fetchProduct("p1");

    expect(result).toEqual(sample);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("http://localhost:8000/api/products/p1");
    expect((init?.headers as Record<string, string>)?.Authorization).toBeUndefined();
  });

  it("encodes the product id", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ id: "a/b", name: "x", model: null, materials: [] }),
    } as Response);
    vi.stubGlobal("fetch", fetchMock);
    await fetchProduct("a/b");
    expect(fetchMock.mock.calls[0][0]).toBe("http://localhost:8000/api/products/a%2Fb");
  });

  it("throws with the backend detail on non-ok response", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      statusText: "Not Found",
      json: async () => ({ detail: "product not found" }),
    } as Response);
    vi.stubGlobal("fetch", fetchMock);
    await expect(fetchProduct("missing")).rejects.toThrow("product not found");
  });

  it("returns null model when product has no binding", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ id: "p2", name: "Unbound", model: null, materials: [] }),
    } as Response);
    vi.stubGlobal("fetch", fetchMock);
    const result = await fetchProduct("p2");
    expect(result.model).toBeNull();
    expect(result.materials).toEqual([]);
  });
});
