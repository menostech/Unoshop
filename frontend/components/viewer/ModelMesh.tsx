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

  const sharedMaterial = useMemo(
    () => new THREE.MeshStandardMaterial({ color: "#cccccc", roughness: 0.8, metalness: 0.1 }),
    []
  );

  const texture = useMemo(() => {
    if (!textureUrl) return null;
    const loader = new THREE.TextureLoader();
    loader.setCrossOrigin("anonymous");
    const tex = loader.load(textureUrl);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, [textureUrl]);

  useEffect(() => {
    sharedMaterial.map = texture;
    sharedMaterial.needsUpdate = true;
    return () => {
      if (texture) texture.dispose();
    };
  }, [texture, sharedMaterial]);

  useEffect(() => {
    scene.traverse((obj) => {
      const mesh = obj as THREE.Mesh;
      if (mesh.isMesh) {
        mesh.material = sharedMaterial;
      }
    });
  }, [scene, sharedMaterial]);

  useEffect(() => {
    return () => sharedMaterial.dispose();
  }, [sharedMaterial]);

  return <primitive object={scene} />;
}
