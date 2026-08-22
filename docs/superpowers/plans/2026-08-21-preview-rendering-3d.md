---
archived-with: 2026-08-22-preview-rendering-3d
status: final
---
# Preview Rendering 3D (Frontend Viewer) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a self-contained Next.js 15 frontend that renders a product's GLB model in a WebGL canvas with real-time material texture switching, plus the admin-UI scaffold copied from `model-management-3d` so the branch runs standalone.

**Architecture:** A public server-rendered route `/products/[id]` renders a client component `ProductViewer` which fetches the public `/api/products/{id}` endpoint (no token), loads the GLB via Drei `useGLTF`, and applies a single shared `MeshStandardMaterial` whose `.map` is swapped on material selection (no model reload). Admin UI (`/admin/*`) is copied verbatim from `model-management-3d` and is additive (separate route group + `components/`).

**Tech Stack:** Next.js 15 (App Router), React 19, TypeScript, three, @react-three/fiber, @react-three/drei. Tests: vitest + @testing-library/react + jsdom.

---

## Frontmatter (required header for this plan file)

```yaml
---
change: preview-rendering-3d
design-doc: docs/superpowers/specs/2026-08-21-preview-rendering-3d-design.md
base-ref: 44f3bb5a53b6b00bd25a5a63ddd4a60042458a52
---
```

## File Structure Overview

```
frontend/
├── package.json                      # + three/r3f/drei + vitest deps & scripts
├── tsconfig.json                     # keep (already has @/* paths)
├── next.config.ts                    # keep
├── vitest.config.ts                  # NEW: jsdom + testing-library setup
├── vitest.setup.ts                   # NEW: jest-dom matchers
├── .env.local.example                # NEW: NEXT_PUBLIC_API_BASE_URL
├── app/
│   ├── layout.tsx                    # root layout (copied, title updated)
│   ├── page.tsx                      # redirect to /admin (copied)
│   ├── globals.css                   # copied (add viewer styles)
│   ├── admin/                        # copied verbatim from model-management-3d
│   │   ├── layout.tsx
│   │   ├── models/page.tsx
│   │   ├── materials/page.tsx
│   │   └── products/page.tsx
│   └── products/[id]/page.tsx        # NEW: server shell -> <ProductViewer>
├── components/
│   ├── edit-asset-form.tsx           # copied verbatim
│   └── viewer/
│       ├── ProductViewer.tsx         # NEW "use client": fetch + orchestrate
│       ├── ModelCanvas.tsx           # NEW: R3F Canvas, lights, OrbitControls, Env, Suspense
│       ├── ModelMesh.tsx             # NEW: useGLTF + shared-material override + texture swap
│       ├── MaterialSwitcher.tsx      # NEW: option list, active highlight, hidden when empty
│       ├── LoadingError.tsx          # NEW: error / empty panels
│       └── ViewerErrorBoundary.tsx   # NEW: catch GLTF load failure
├── lib/
│   ├── api.ts                        # extend: + ProductDetail types + fetchProduct(id)
│   └── webgl.ts                      # NEW: isWebGLAvailable()
└── tests/
    ├── lib/api.test.ts               # fetchProduct (mock fetch)
    └── viewer/
        ├── MaterialSwitcher.test.tsx
        └── LoadingError.test.tsx
```

---

## Task 1: Scaffold `frontend/` base + copy admin-UI scaffold

**Files:**
- Create: `frontend/package.json`, `frontend/.env.local.example`, `frontend/vitest.config.ts`, `frontend/vitest.setup.ts`
- Copy (verbatim from `../model-management-3d/frontend/`): `app/layout.tsx`, `app/page.tsx`, `app/globals.css`, `app/admin/layout.tsx`, `app/admin/models/page.tsx`, `app/admin/materials/page.tsx`, `app/admin/products/page.tsx`, `components/edit-asset-form.tsx`, `lib/api.ts`, `tsconfig.json`, `next.config.ts`
- Test: `frontend/tests/lib/api.test.ts`, `frontend/tests/viewer/MaterialSwitcher.test.tsx`, `frontend/tests/viewer/LoadingError.test.tsx` (created in later tasks)

Maps to open-phase tasks: **1.1 Scaffold**, **1.2 Add deps (three/r3f/drei added here)**, **1.3 Configure API base URL**, plus D8 (self-contained superset).

- [x] **Step 1: Copy the verbatim admin-UI scaffold from `model-management-3d`**

Run from the repo root of the worktree (`D:\projects\unoshop\.worktrees\preview-rendering-3d`):

```powershell
$src = "..\model-management-3d\frontend"
$dst = "frontend"
mkdir -Force "$dst\app\admin\models","$dst\app\admin\materials","$dst\app\admin\products","$dst\components","$dst\lib" | Out-Null
Copy-Item "$src\app\layout.tsx" "$dst\app\layout.tsx"
Copy-Item "$src\app\page.tsx" "$dst\app\page.tsx"
Copy-Item "$src\app\globals.css" "$dst\app\globals.css"
Copy-Item "$src\app\admin\layout.tsx" "$dst\app\admin\layout.tsx"
Copy-Item "$src\app\admin\models\page.tsx" "$dst\app\admin\models\page.tsx"
Copy-Item "$src\app\admin\materials\page.tsx" "$dst\app\admin\materials\page.tsx"
Copy-Item "$src\app\admin\products\page.tsx" "$dst\app\admin\products\page.tsx"
Copy-Item "$src\components\edit-asset-form.tsx" "$dst\components\edit-asset-form.tsx"
Copy-Item "$src\lib\api.ts" "$dst\lib\api.ts"
Copy-Item "$src\tsconfig.json" "$dst\tsconfig.json"
Copy-Item "$src\next.config.ts" "$dst\next.config.ts"
```

The copied `lib/api.ts` content is the `model-management-3d` admin-token client (will be extended in Task 2). The copied `app/layout.tsx` title is "Unoshop Admin" — update it later in Task 9. Leave as-is for now.

- [x] **Step 2: Write `frontend/package.json` (adds three/r3f/drei + vitest)**

```json
{
  "name": "unoshop-frontend",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "test": "vitest run",
    "test:watch": "vitest"
  },
  "dependencies": {
    "@react-three/drei": "^9.114.0",
    "@react-three/fiber": "^8.17.0",
    "next": "^15.1.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "three": "^0.169.0"
  },
  "devDependencies": {
    "@testing-library/jest-dom": "^6.6.0",
    "@testing-library/react": "^16.0.0",
    "@types/node": "^22.10.0",
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "@types/three": "^0.169.0",
    "@vitejs/plugin-react": "^4.3.0",
    "jsdom": "^25.0.0",
    "typescript": "^5.7.0",
    "vitest": "^2.1.0"
  }
}
```

Note: `@react-three/fiber` v8 is the React 19-compatible line; `@react-three/drei` v9 pairs with it. `@types/three` must match the `three` minor.

- [x] **Step 3: Write `frontend/.env.local.example`**

```bash
# Base URL of the FastAPI backend (asset + public product APIs)
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
# Admin token ONLY for the /admin/* pages (NOT used by the public viewer)
NEXT_PUBLIC_ADMIN_API_TOKEN=
```

- [x] **Step 4: Write `frontend/vitest.config.ts`**

```ts
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import path from "node:path";

export default defineConfig({
  plugins: [react()],
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./vitest.setup.ts"],
    include: ["tests/**/*.test.{ts,tsx}"],
  },
  resolve: {
    alias: { "@": path.resolve(__dirname, ".") },
  },
});
```

- [x] **Step 5: Write `frontend/vitest.setup.ts`**

```ts
import "@testing-library/jest-dom/vitest";
```

- [x] **Step 6: Install dependencies**

Run: `cd frontend && npm install`
Expected: installs without peer-dep resolution errors. If a peer conflict appears, add `--legacy-peer-deps`.

- [x] **Step 7: Commit**

```bash
git add frontend/package.json frontend/.env.local.example frontend/vitest.config.ts frontend/vitest.setup.ts frontend/app frontend/components frontend/lib frontend/tsconfig.json frontend/next.config.ts
git commit -m "chore: scaffold frontend base and copy admin-UI scaffold"
```

---

## Task 2: Extend `lib/api.ts` with public `fetchProduct` (TDD)

**Files:**
- Modify: `frontend/lib/api.ts` (append public types + `fetchProduct`)
- Test: `frontend/tests/lib/api.test.ts`

Maps to open-phase tasks: **2.2 Fetch product binding metadata**. Maps to spec: `three-d-viewer` "Load and render product model".

This task follows TDD: write the failing test first, then implement.

- [x] **Step 1: Write the failing test `frontend/tests/lib/api.test.ts`**

```ts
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
```

- [x] **Step 2: Run the test to verify it fails**

Run: `cd frontend && npx vitest run tests/lib/api.test.ts`
Expected: FAIL — `fetchProduct` / `ProductDetailOut` are not exported yet.

- [x] **Step 3: Append the public types and `fetchProduct` to `frontend/lib/api.ts`**

Add at the end of the copied `lib/api.ts` (do NOT modify the existing admin `api()`, `assetUrl`, or admin functions — keep them intact):

```ts
// ---- Public product detail (NO admin token) ----

export type ProductDetailModel = {
  id: string;
  name: string;
  asset_url: string;
};

export type ProductDetailMaterial = {
  id: string;
  name: string;
  asset_url: string;
};

export type ProductDetailOut = {
  id: string;
  name: string;
  model: ProductDetailModel | null;
  materials: ProductDetailMaterial[];
};

export async function fetchProduct(id: string): Promise<ProductDetailOut> {
  const res = await fetch(`${API_BASE}/api/products/${encodeURIComponent(id)}`);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      // non-JSON error body; keep statusText
    }
    throw new Error(detail);
  }
  return res.json() as Promise<ProductDetailOut>;
}
```

- [x] **Step 4: Run the test to verify it passes**

Run: `cd frontend && npx vitest run tests/lib/api.test.ts`
Expected: PASS (4 tests).

- [x] **Step 5: Commit**

```bash
git add frontend/lib/api.ts frontend/tests/lib/api.test.ts
git commit -m "feat: add public fetchProduct and ProductDetail types"
```

---

## Task 3: WebGL detection utility

**Files:**
- Create: `frontend/lib/webgl.ts`

Maps to open-phase tasks: **3.6 WebGL support detection with fallback**. Maps to spec: `three-d-viewer` "Model fails to load" (graceful degradation).

- [x] **Step 1: Write `frontend/lib/webgl.ts`**

```ts
export function isWebGLAvailable(): boolean {
  if (typeof window === "undefined") return false;
  try {
    const canvas = document.createElement("canvas");
    return !!(
      window.WebGLRenderingContext &&
      (canvas.getContext("webgl") || canvas.getContext("experimental-webgl"))
    );
  } catch {
    return false;
  }
}
```

- [x] **Step 2: Commit**

```bash
git add frontend/lib/webgl.ts
git commit -m "feat: add WebGL availability detection helper"
```

---

## Task 4: `LoadingError` fallback panels (TDD)

**Files:**
- Create: `frontend/components/viewer/LoadingError.tsx`
- Test: `frontend/tests/viewer/LoadingError.test.tsx`

Maps to open-phase tasks: **2.3 Handle loading/error states**, **3.3 Show loading/error fallback**. Maps to specs: `three-d-viewer` "Model fails to load" (error panel) and `material-switching` "Product has no selectable materials" (empty panel).

TDD: test first, then implement.

- [x] **Step 1: Write the failing test `frontend/tests/viewer/LoadingError.test.tsx`**

```tsx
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
```

- [x] **Step 2: Run the test to verify it fails**

Run: `cd frontend && npx vitest run tests/viewer/LoadingError.test.tsx`
Expected: FAIL — module not found.

- [x] **Step 3: Write `frontend/components/viewer/LoadingError.tsx`**

```tsx
export type LoadingErrorVariant = "error" | "empty";

export default function LoadingError({
  variant,
  message,
}: {
  variant: LoadingErrorVariant;
  message: string;
}) {
  const role = variant === "error" ? "alert" : "status";
  const className = variant === "error" ? "viewer-panel viewer-error" : "viewer-panel viewer-empty";
  return (
    <div className={className} role={role}>
      {variant === "error" ? "⚠ " : ""}
      {message}
    </div>
  );
}
```

- [x] **Step 4: Run the test to verify it passes**

Run: `cd frontend && npx vitest run tests/viewer/LoadingError.test.tsx`
Expected: PASS (2 tests).

- [x] **Step 5: Commit**

```bash
git add frontend/components/viewer/LoadingError.tsx frontend/tests/viewer/LoadingError.test.tsx
git commit -m "feat: add LoadingError fallback panels"
```

---

## Task 5: `MaterialSwitcher` option list (TDD)

**Files:**
- Create: `frontend/components/viewer/MaterialSwitcher.tsx`
- Test: `frontend/tests/viewer/MaterialSwitcher.test.tsx`

Maps to open-phase tasks: **4.1 Render option list**, **4.3 Highlight active**, **4.4 Hide when no materials**. Maps to specs: `three-d-viewer` "Selected material is highlighted" + `material-switching` "one option per material with its name" and "hides the switcher when no materials".

TDD: test first, then implement.

- [x] **Step 1: Write the failing test `frontend/tests/viewer/MaterialSwitcher.test.tsx`**

```tsx
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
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

  it("calls onSelect with the clicked material id", async () => {
    const onSelect = vi.fn();
    render(<MaterialSwitcher materials={options} selectedId="mat1" onSelect={onSelect} />);
    await userEvent.click(screen.getByRole("radio", { name: "Walnut" }));
    expect(onSelect).toHaveBeenCalledWith("mat2");
  });

  it("renders nothing when there are no materials", () => {
    const { container } = render(
      <MaterialSwitcher materials={[]} selectedId={null} onSelect={() => {}} />
    );
    expect(container).toBeEmptyDOMElement();
  });
});
```

Note: `@testing-library/user-event` is not in the package.json deps list yet; add it to `devDependencies` of `frontend/package.json` (version `^14.5.0`) and re-run `npm install` before running this test. Alternatively use `fireEvent` from `@testing-library/react` to avoid the extra dep — if you prefer, replace `userEvent.click(...)` with `fireEvent.click(...)`.

- [x] **Step 2: Run the test to verify it fails**

Run: `cd frontend && npx vitest run tests/viewer/MaterialSwitcher.test.tsx`
Expected: FAIL — module not found.

- [x] **Step 3: Write `frontend/components/viewer/MaterialSwitcher.tsx`**

```tsx
"use client";

export type MaterialOption = { id: string; name: string };

export default function MaterialSwitcher({
  materials,
  selectedId,
  onSelect,
}: {
  materials: MaterialOption[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  if (materials.length === 0) return null;

  return (
    <div className="material-switcher" role="radiogroup" aria-label="Material">
      {materials.map((m) => {
        const active = selectedId === m.id;
        return (
          <button
            key={m.id}
            type="button"
            role="radio"
            aria-checked={active}
            className={active ? "material-option active" : "material-option"}
            onClick={() => onSelect(m.id)}
          >
            {m.name}
          </button>
        );
      })}
    </div>
  );
}
```

- [x] **Step 4: Run the test to verify it passes**

Run: `cd frontend && npx vitest run tests/viewer/MaterialSwitcher.test.tsx`
Expected: PASS (4 tests).

- [x] **Step 5: Commit**

```bash
git add frontend/components/viewer/MaterialSwitcher.tsx frontend/tests/viewer/MaterialSwitcher.test.tsx frontend/package.json
git commit -m "feat: add MaterialSwitcher option list with active highlight"
```

---

## Task 6: `ModelMesh` — GLTF load + shared-material texture swap

**Files:**
- Create: `frontend/components/viewer/ModelMesh.tsx`

Maps to open-phase tasks: **3.2 Load GLB via useGLTF**, **4.2 Texture swap with needsUpdate**. Maps to spec: `three-d-viewer` "Load and render product model" + "Real-time material switching".

This is **manual-verification only** (WebGL/jsdom cannot run R3F). No automated test; verified in Task 10 with a sample GLB.

- [x] **Step 1: Write `frontend/components/viewer/ModelMesh.tsx`**

```tsx
"use client";

import { useEffect, useMemo } from "react";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";

export default function ModelMesh({
  url,
  textureUrl,
}: {
  url: string;
  textureUrl: string | null;
}) {
  const { scene } = useGLTF(url);

  // One shared PBR material overlaid on every mesh so the surface
  // texture can be swapped in real time without reloading the GLB.
  const sharedMaterial = useMemo(
    () => new THREE.MeshStandardMaterial({ color: "#cccccc", roughness: 0.8, metalness: 0.1 }),
    []
  );

  const texture = useMemo(() => {
    if (!textureUrl) return null;
    const loader = new THREE.TextureLoader();
    loader.setCrossOrigin("anonymous");
    return loader.load(textureUrl);
  }, [textureUrl]);

  // Apply / swap the albedo map on selection.
  useEffect(() => {
    sharedMaterial.map = texture;
    sharedMaterial.needsUpdate = true;
  }, [texture, sharedMaterial]);

  // Override every mesh's material with the shared one after load.
  useEffect(() => {
    scene.traverse((obj) => {
      const mesh = obj as THREE.Mesh;
      if (mesh.isMesh) {
        mesh.material = sharedMaterial;
      }
    });
  }, [scene, sharedMaterial]);

  return <primitive object={scene} />;
}
```

Notes:
- `useGLTF` caches the parsed GLB in the three.js loader cache, so repeated selections never re-fetch the model.
- `loader.setCrossOrigin("anonymous")` is required because the asset is served from a different origin (`NEXT_PUBLIC_API_BASE_URL`) than the frontend; the backend must send CORS headers for `/api/assets/*`.
- `useGLTF.preload(url)` may be called from `ProductViewer` for eager loading (optional).

- [x] **Step 2: Commit**

```bash
git add frontend/components/viewer/ModelMesh.tsx
git commit -m "feat: ModelMesh loads GLB and swaps albedo via shared material"
```

---

## Task 7: `ModelCanvas` — R3F Canvas, lights, controls, environment

**Files:**
- Create: `frontend/components/viewer/ModelCanvas.tsx`

Maps to open-phase tasks: **3.1 Canvas + Suspense**, **3.4 OrbitControls (damping, clamp, pan)**, **3.5 ambient + directional lighting**, and D6 (Environment preset). Maps to spec: `three-d-viewer` "Orbit and zoom inspection".

Manual-verification only (WebGL).

- [x] **Step 1: Write `frontend/components/viewer/ModelCanvas.tsx`**

```tsx
"use client";

import { Suspense } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment } from "@react-three/drei";
import ModelMesh from "./ModelMesh";

export default function ModelCanvas({
  modelUrl,
  textureUrl,
}: {
  modelUrl: string;
  textureUrl: string | null;
}) {
  return (
    <Canvas camera={{ position: [0, 1, 3], fov: 50 }} dpr={[1, 2]}>
      <ambientLight intensity={0.6} />
      <directionalLight position={[5, 5, 5]} intensity={1} />
      <Suspense fallback={null}>
        <ModelMesh url={modelUrl} textureUrl={textureUrl} />
        <Environment preset="studio" />
      </Suspense>
      <OrbitControls
        enableDamping
        dampingFactor={0.1}
        minDistance={1}
        maxDistance={10}
        enablePan
      />
    </Canvas>
  );
}
```

Notes / risk (D6): `<Environment preset="studio" />` fetches a small HDR from a CDN at runtime. If the runtime is offline or the CDN is blocked, this throws inside the Suspense and can blank the scene. To degrade gracefully, wrap it so its failure does not crash the viewer: keep it inside the `<Suspense>` (done) AND, if offline verification shows a blank canvas, either (a) remove `<Environment>` (ambient + directional lights remain and are sufficient for albedo-only shading) or (b) give it its own error boundary. Prefer removing it first if it causes trouble; document the decision.

- [x] **Step 2: Commit**

```bash
git add frontend/components/viewer/ModelCanvas.tsx
git commit -m "feat: ModelCanvas with R3F, lights, OrbitControls, Environment"
```

---

## Task 8: `ViewerErrorBoundary`

**Files:**
- Create: `frontend/components/viewer/ViewerErrorBoundary.tsx`

Maps to open-phase tasks: **3.3 error fallback** (GLTF load failure path). Maps to spec: `three-d-viewer` "Model fails to load".

Manual-verification only.

- [x] **Step 1: Write `frontend/components/viewer/ViewerErrorBoundary.tsx`**

```tsx
"use client";

import { Component, type ReactNode } from "react";

export default class ViewerErrorBoundary extends Component<
  { onError: (message: string) => void; children: ReactNode },
  { hasError: boolean }
> {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error: unknown) {
    const message = error instanceof Error ? error.message : "Failed to load 3D model";
    this.props.onError(message);
  }

  render() {
    if (this.state.hasError) return null;
    return this.props.children;
  }
}
```

Note: R3F forwards render-time errors from inside the `<Canvas>` reconciler to the surrounding React error boundary, so wrapping `<ModelCanvas>` with this boundary catches `useGLTF` load failures.

- [x] **Step 2: Commit**

```bash
git add frontend/components/viewer/ViewerErrorBoundary.tsx
git commit -m "feat: ViewerErrorBoundary catches GLTF load failures"
```

---

## Task 9: `ProductViewer` orchestration + product detail route + styles

**Files:**
- Create: `frontend/components/viewer/ProductViewer.tsx`
- Create: `frontend/app/products/[id]/page.tsx`
- Modify: `frontend/app/layout.tsx` (title), `frontend/app/page.tsx` (redirect target), `frontend/app/globals.css` (viewer styles)
- Modify: `frontend/lib/api.ts` (preload hook is optional; no change required)

Maps to open-phase tasks: **2.1 product detail route**, **2.2 fetch (fetchProduct)**, **2.3 loading/error states**, **3.3 loading overlay via useProgress**, **3.6 WebGL fallback**, **4.1/4.3/4.4 switcher wiring**. Maps to all spec scenarios.

- [x] **Step 1: Write `frontend/components/viewer/ProductViewer.tsx`**

```tsx
"use client";

import { useEffect, useMemo, useState } from "react";
import { useProgress } from "@react-three/drei";
import { fetchProduct, type ProductDetailOut } from "@/lib/api";
import { isWebGLAvailable } from "@/lib/webgl";
import { assetUrl } from "@/lib/api";
import ModelCanvas from "./ModelCanvas";
import MaterialSwitcher from "./MaterialSwitcher";
import LoadingError from "./LoadingError";
import ViewerErrorBoundary from "./ViewerErrorBoundary";

function LoadingOverlay() {
  const { active, progress } = useProgress();
  if (!active) return null;
  return (
    <div className="viewer-panel viewer-loading" role="status">
      Loading 3D model… {Math.round(progress)}%
    </div>
  );
}

export default function ProductViewer({ productId }: { productId: string }) {
  const [product, setProduct] = useState<ProductDetailOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState("");
  const [modelError, setModelError] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [webgl, setWebgl] = useState(true);

  useEffect(() => {
    setWebgl(isWebGLAvailable());
    let cancelled = false;
    setLoading(true);
    setFetchError("");
    fetchProduct(productId)
      .then((p) => {
        if (cancelled) return;
        setProduct(p);
        setSelectedId(p.materials[0]?.id ?? null);
      })
      .catch((e) => {
        if (cancelled) return;
        setFetchError(String(e));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [productId]);

  const selectedMaterial = useMemo(
    () => product?.materials.find((m) => m.id === selectedId) ?? null,
    [product, selectedId]
  );
  const textureUrl = selectedMaterial ? assetUrl(selectedMaterial.asset_url) : null;

  if (loading) return <LoadingOverlay />;
  if (fetchError) return <LoadingError variant="error" message={fetchError} />;
  if (!product) return <LoadingError variant="error" message="Product not found" />;
  if (!webgl) return <LoadingError variant="error" message="WebGL is not supported on this device" />;
  if (!product.model) return <LoadingError variant="empty" message="No 3D model for this product" />;
  if (modelError) return <LoadingError variant="error" message={modelError} />;

  return (
    <div className="product-viewer">
      <h1>{product.name}</h1>
      <div className="viewer-stage">
        <ViewerErrorBoundary onError={setModelError}>
          <ModelCanvas modelUrl={assetUrl(product.model.asset_url)} textureUrl={textureUrl} />
        </ViewerErrorBoundary>
        <LoadingOverlay />
      </div>
      <MaterialSwitcher
        materials={product.materials.map((m) => ({ id: m.id, name: m.name }))}
        selectedId={selectedId}
        onSelect={setSelectedId}
      />
    </div>
  );
}
```

- [x] **Step 2: Write `frontend/app/products/[id]/page.tsx`**

```tsx
import ProductViewer from "@/components/viewer/ProductViewer";

export default function ProductDetailPage({ params }: { params: { id: string } }) {
  return (
    <main className="product-detail">
      <ProductViewer productId={params.id} />
    </main>
  );
}
```

Note: In Next.js 15, `params` is a Promise in async server components, but for a synchronous server component receiving `params` it is still passed as a plain object at this App Router version. If the build complains that `params` is a Promise, change the signature to `async ({ params }: { params: Promise<{ id: string }> })` and `const { id } = await params;`. Keep this fallback in mind if `npm run build` errors on `params`.

- [x] **Step 3: Update `frontend/app/layout.tsx` title**

Change `metadata.title` from `"Unoshop Admin"` to `"Unoshop"`. (Rest of the file unchanged.)

- [x] **Step 4: Update `frontend/app/page.tsx` redirect target**

Change `redirect("/admin/models")` to `redirect("/admin")` so the standalone branch lands on the admin nav (the products index does not exist yet). Keep it a server component.

- [x] **Step 5: Append viewer styles to `frontend/app/globals.css`**

```css
.product-detail {
  max-width: 960px;
  margin: 0 auto;
}

.product-viewer .viewer-stage {
  position: relative;
  width: 100%;
  aspect-ratio: 4 / 3;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
}

.product-viewer .viewer-stage canvas {
  display: block;
  width: 100% !important;
  height: 100% !important;
}

.viewer-panel {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 1rem;
  font-weight: 500;
}

.viewer-error {
  color: #b00020;
  background: #fff3f3;
}

.viewer-empty {
  color: #555;
  background: #fafafa;
}

.viewer-loading {
  color: #333;
  background: rgba(255, 255, 255, 0.7);
}

.material-switcher {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 1rem;
}

.material-option {
  padding: 0.5rem 0.75rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
  font: inherit;
}

.material-option.active {
  border-color: #0366d6;
  background: #e7f0fb;
  font-weight: 600;
}
```

- [x] **Step 6: Commit**

```bash
git add frontend/components/viewer/ProductViewer.tsx frontend/app/products/'[id]'/page.tsx frontend/app/layout.tsx frontend/app/page.tsx frontend/app/globals.css
git commit -m "feat: ProductViewer orchestration and product detail route"
```

---

## Task 10: Build + verify (automated + manual)

**Files:** none new; verification only.

Maps to open-phase tasks: **5.1 sample GLB test**, **5.2 loading/error states**. Maps to all spec scenarios (final acceptance).

- [x] **Step 1: Install deps (if not already)**

Run: `cd frontend && npm install`
Expected: clean install.

- [x] **Step 2: Run unit/component tests**

Run: `cd frontend && npx vitest run`
Expected: PASS — `api.test.ts` (4), `LoadingError.test.tsx` (2), `MaterialSwitcher.test.tsx` (4) = 10 tests green.

- [x] **Step 3: Run production build**

Run: `cd frontend && npm run build`
Expected: Next.js compiles `/products/[id]`, `/admin/*`, and the viewer route groups with no type errors. If `params` Promise error appears, apply the async/`await params` fix from Task 9 Step 2 note, then rebuild.

- [x] **Step 4: Manual 3D verification with a sample GLB**

This step **cannot be automated** (jsdom has no WebGL). Perform in a browser:

1. Start the backend (`model-management-3d`) so `/api/products/{id}`, `/api/assets/models/{id}`, `/api/assets/materials/{id}` are reachable; set `NEXT_PUBLIC_API_BASE_URL` accordingly in `frontend/.env.local`.
2. Start the frontend: `cd frontend && npm run dev`, open `http://localhost:3000/products/<id>` for a product that has a bound model + ≥2 materials.
3. Verify **spec `three-d-viewer`**:
   - Model loads and renders in the canvas (Scenario: product page opens with a model).
   - Loading overlay shows % while downloading (Scenario: model still loading).
   - Drag = orbit, scroll = zoom (clamped 1–10), right-drag = pan, with damping (Scenario: orbit/zoom/pan).
4. Verify **spec `material-switching`**:
   - One named button per material (Scenario: multiple materials).
   - Clicking a material immediately changes the surface texture, no model reload (Scenario: select another material).
   - Active button is highlighted (Scenario: selected highlighted).
5. Verify **empty / error**:
   - Product with no model → "No 3D model" panel (Scenario: no selectable materials / empty).
   - Product with model but no materials → model renders, switcher hidden (Scenario: no materials).
   - Point `model.asset_url` at an unreachable/invalid URL → error panel, not blank canvas (Scenario: model fails to load).
6. Validate the embedded-material risk (D4/Risk): confirm a sample GLB that ships its own materials still visibly changes texture after the shared-material override is applied. If it does NOT change, the override traversal in `ModelMesh` must be inspected (ensure `mesh.material = sharedMaterial` runs after `useGLTF` resolves).

- [x] **Step 5: Commit (optional, only if build/config fixes were needed)**

```bash
git add -A && git commit -m "build: verify frontend build and tests pass"
```

---

## Self-Review Summary (per writing-plans skill)

**Spec coverage check:**
- `three-d-viewer` "Load and render product model" → Tasks 2, 6, 7, 9. ✓
- "Model still loading" → Task 9 `LoadingOverlay` (useProgress). ✓
- "Model fails to load" → Tasks 8 + 9 error panel. ✓
- "Orbit and zoom inspection" → Task 7 OrbitControls. ✓
- `three-d-viewer` "Real-time material switching" → Tasks 6 + 9. ✓
- "Selected material highlighted" → Task 5. ✓
- `material-switching` "one option per material" → Task 5. ✓
- "hide switcher when no materials" → Task 5 (returns null) + Task 9 wiring. ✓

**Placeholder scan:** No TBD/TODO. All code steps show full code. Copied admin files are referenced by explicit `cp` commands plus the known source content.

**Type consistency:** `ProductDetailOut`/`ProductDetailModel`/`ProductDetailMaterial` defined in Task 2 and reused in Tasks 5 (`MaterialOption` is a local subset), 6, 7, 9. `assetUrl` and `fetchProduct` from `lib/api.ts` used consistently. `LoadingError` variant `"error" | "empty"` matches Task 4 definition. `MaterialSwitcher` props (`materials`, `selectedId`, `onSelect`) match Task 5. `ModelCanvas`/`ModelMesh` props (`modelUrl`/`url`, `textureUrl`) match.

**TDD vs manual mapping:**
- TDD (red/green): Task 2 (`fetchProduct`), Task 4 (`LoadingError`), Task 5 (`MaterialSwitcher`).
- Manual verification: Tasks 6, 7, 8, 9 canvas behavior + Task 10 manual 3D check (WebGL unavailable in jsdom).
