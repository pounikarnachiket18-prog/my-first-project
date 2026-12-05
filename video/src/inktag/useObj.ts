import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";
import { OBJLoader } from "three/examples/jsm/loaders/OBJLoader.js";

const cache = new Map<string, Promise<THREE.BufferGeometry>>();

// Loads an OBJ once, merges it to a single centred geometry (unit: metres-ish, longest side = 1).
const load = (file: string) => {
  if (!cache.has(file)) {
    cache.set(
      file,
      fetch(staticFile(file))
        .then((r) => r.text())
        .then((txt) => {
          const obj = new OBJLoader().parse(txt);
          let geo: THREE.BufferGeometry | null = null;
          obj.traverse((c) => {
            if ((c as THREE.Mesh).isMesh && !geo) geo = (c as THREE.Mesh).geometry as THREE.BufferGeometry;
          });
          const g = geo! as THREE.BufferGeometry;
          g.computeBoundingBox();
          const bb = g.boundingBox!;
          const c = bb.getCenter(new THREE.Vector3());
          const s = bb.getSize(new THREE.Vector3());
          g.translate(-c.x, -c.y, -c.z);
          const k = 1 / Math.max(s.x, s.y, s.z);
          g.scale(k, k, k);
          g.computeVertexNormals();
          return g;
        }),
    );
  }
  return cache.get(file)!;
};

export const useObj = (file: string) => {
  const [geo, setGeo] = useState<THREE.BufferGeometry | null>(null);
  const [handle] = useState(() => delayRender("obj " + file));
  useEffect(() => {
    load(file).then((g) => {
      setGeo(g);
      continueRender(handle);
    });
  }, [file, handle]);
  return geo;
};
