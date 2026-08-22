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
