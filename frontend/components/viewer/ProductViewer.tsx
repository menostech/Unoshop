"use client";

import { useEffect, useMemo, useState } from "react";
import { useProgress } from "@react-three/drei";
import { fetchProduct, assetUrl, type ProductDetailOut } from "@/lib/api";
import { isWebGLAvailable } from "@/lib/webgl";
import ModelCanvas from "./ModelCanvas";
import MaterialSwitcher from "./MaterialSwitcher";
import LoadingError from "./LoadingError";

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
        <ModelCanvas
          modelUrl={assetUrl(product.model.asset_url)}
          textureUrl={textureUrl}
          onError={setModelError}
        />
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
