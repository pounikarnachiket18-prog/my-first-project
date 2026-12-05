// Studio stage, lighting and camera rig shared by every shot.
import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { AbsoluteFill } from "remotion";
import { H, V3, W } from "./timeline";
import { counterTex, kiranaTex } from "./tex";

export const Env: React.FC<{ intensity?: number; exposure?: number }> = ({ intensity = 0.55, exposure = 1 }) => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
  }, [gl, scene]);
  scene.environmentIntensity = intensity;
  gl.toneMappingExposure = exposure;
  return null;
};

export const CamRig: React.FC<{ pos: V3; look: V3; fov?: number }> = ({ pos, look, fov = 30 }) => {
  const { camera } = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(...pos);
  cam.fov = fov;
  cam.near = 0.5;
  cam.far = 2000;
  cam.lookAt(...look);
  cam.updateProjectionMatrix();
  return null;
};

/** soft key from upper-left, cool fill, warm rim — product-shot lighting */
export const Lights: React.FC<{ focus?: V3; size?: number; keyI?: number; keyColor?: string; rim?: string; rimI?: number; dir?: V3 }> = ({ focus = [0, 0, 0], size = 30, keyI = 2.6, keyColor = "#fff4e6", rim = "#a9c4ff", rimI = 1.1, dir = [-40, 90, 50] }) => {
  const light = useRef<THREE.DirectionalLight>(null);
  useLayoutEffect(() => {
    const l = light.current!;
    l.target.position.set(...focus);
    l.target.updateMatrixWorld();
    const c = l.shadow.camera;
    c.left = c.bottom = -size;
    c.right = c.top = size;
    c.near = 1;
    c.far = 400;
    c.updateProjectionMatrix();
  });
  return (
    <>
      <hemisphereLight args={["#dfe6f0", "#3a3530", 0.5]} />
      <directionalLight
        ref={light}
        position={[focus[0] + dir[0], focus[1] + dir[1], focus[2] + dir[2]]}
        intensity={keyI}
        color={keyColor}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0005}
        shadow-normalBias={0.03}
        shadow-radius={6}
      />
      <directionalLight position={[focus[0] + 60, focus[1] + 20, focus[2] - 40]} intensity={rimI} color={rim} />
    </>
  );
};

/** Indian shop counter: matte stone-grey top, blurred kirana shelves behind */
export const Counter: React.FC<{ shop?: number }> = ({ shop = 1 }) => {
  const top = counterTex();
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 120]} receiveShadow>
        <planeGeometry args={[600, 360]} />
        <meshStandardMaterial map={top} roughness={0.75} color="#d6d3cc" />
      </mesh>
      {shop > 0 && (
        <mesh position={[0, 55, -75]}>
          <planeGeometry args={[300, 150]} />
          <meshBasicMaterial map={kiranaTex()} toneMapped={false} color={new THREE.Color(0.75 * shop, 0.72 * shop, 0.7 * shop)} />
        </mesh>
      )}
    </>
  );
};

/** dark product studio: charcoal wall with a soft horizontal seam (as in the reference) */
export const DarkStudio: React.FC = () => (
  <>
    <mesh position={[0, 0, -60]}>
      <planeGeometry args={[800, 800]} />
      <meshStandardMaterial color="#2b2e33" roughness={0.9} />
    </mesh>
    <mesh position={[0, -26, -40]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[800, 200]} />
      <meshStandardMaterial color="#3a3d42" roughness={0.85} />
    </mesh>
  </>
);

const GL = { antialias: true, preserveDrawingBuffer: true, alpha: true } as const;
export const Plate: React.FC<{ children: React.ReactNode; bg?: string; style?: React.CSSProperties }> = ({ children, bg = "#2b2e33", style }) => (
  <AbsoluteFill style={{ background: bg, ...style }}>
    <ThreeCanvas width={W} height={H} dpr={1} shadows gl={GL} camera={{ fov: 30 }}>
      {children}
    </ThreeCanvas>
  </AbsoluteFill>
);

const UP = new THREE.Vector3(0, 1, 0);
/** quaternion that turns an object's +z towards the camera */
export const faceQuat = (obj: V3, cam: V3) =>
  new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(new THREE.Vector3(...cam), new THREE.Vector3(...obj), UP));
export const eulerQuat = (x: number, y: number, z: number) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z));
export const slerp = (a: THREE.Quaternion, b: THREE.Quaternion, t: number) => a.clone().slerp(b, t);
export const mix3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
