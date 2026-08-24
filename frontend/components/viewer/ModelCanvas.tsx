"use client";

import { Suspense } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import ModelMesh from "./ModelMesh";
import ViewerErrorBoundary from "./ViewerErrorBoundary";

export default function ModelCanvas({
  modelUrl,
  textureUrl,
  onError,
}: {
  modelUrl: string;
  textureUrl: string | null;
  onError: (message: string) => void;
}) {
  return (
    <Canvas camera={{ position: [0, 1, 3], fov: 50 }} dpr={[1, 2]}>
      <ambientLight intensity={0.6} />
      <directionalLight position={[5, 5, 5]} intensity={1} />
      <OrbitControls
        enableDamping
        dampingFactor={0.1}
        minDistance={1}
        maxDistance={10}
        enablePan
      />
      <ViewerErrorBoundary onError={onError}>
        <Suspense fallback={null}>
          <ModelMesh url={modelUrl} textureUrl={textureUrl} />
        </Suspense>
      </ViewerErrorBoundary>
    </Canvas>
  );
}
