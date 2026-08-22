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
