import React, { useMemo } from "react";
import * as THREE from "three";
import { M, IR_RED } from "./tex";
import { SideBuffer } from "./parts";
import { Env, CameraRig } from "./world";
import { BUF_LEN, easeInOut, smooth } from "./timeline";

export const CUT_LEN = 315; // frames (10.5 s)

/** spring compression in the cutaway, local frame lf */
export const cutCompAt = (lf: number) => {
  const cyc = (a: number) => {
    // press 30 f, hold 10 f, release 32 f
    const x = lf - a;
    if (x < 0 || x > 72) return 0;
    if (x < 30) return easeInOut(x / 30);
    if (x < 40) return 1;
    return 1 - easeInOut((x - 40) / 32);
  };
  return 0.115 * Math.max(cyc(58), cyc(150), cyc(232));
};
/** where the opposing buffer face is (x of contact), incl. approach/retreat */
export const opposingFaceAt = (lf: number) => {
  const c = cutCompAt(lf);
  const contact = BUF_LEN - c;
  // between pushes the other coach eases off slightly, leaving a small gap
  const gap = 0.06 * (1 - smooth((lf - 40) / 18)) + 0.03 * Math.max(0, Math.sin(((lf - 130) / 20) * Math.PI)) * (lf > 130 && lf < 150 ? 1 : 0) + 0.03 * Math.max(0, Math.sin(((lf - 212) / 20) * Math.PI)) * (lf > 212 && lf < 232 ? 1 : 0);
  return contact + gap;
};

export const cutCamAt = (lf: number) => {
  // opens close on the buffer head (continuity with the push-in), then reveals
  const t = easeInOut(lf / 30);
  const s = lf / CUT_LEN;
  const pos: [number, number, number] = [
    0.62 + (0.3 - 0.62) * t + 0.02 * s,
    0.0 + (-0.02 - 0.0) * t,
    0.8 + (2.55 - 0.8) * t - 0.25 * s,
  ];
  const tgt: [number, number, number] = [0.62 + (0.3 - 0.62) * t + 0.015 * s, -0.04 * t, 0];
  return { pos, tgt, fov: 40 };
};

export const Headstock: React.FC<{ bracketMat?: THREE.Material; plain?: boolean }> = ({ bracketMat, plain }) => {
  const g = useMemo(() => {
    const block = new THREE.BoxGeometry(0.3, 1.0, 0.7);
    block.translate(-0.15, -0.05, -0.35);
    // gusset bracket under the buffer, cut through its middle
    const s = new THREE.Shape();
    s.moveTo(0.0, -0.17);
    s.lineTo(0.2, -0.17);
    s.lineTo(0.2, -0.2);
    s.lineTo(0.03, -0.46);
    s.lineTo(0.0, -0.46);
    const gus = new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: false });
    gus.translate(0, 0, -0.05);
    const gusCap = new THREE.ShapeGeometry(s);
    const foot = new THREE.BoxGeometry(0.06, 0.16, 0.3);
    foot.translate(0.03, -0.44, -0.15);
    const bolt = new THREE.CylinderGeometry(0.022, 0.022, 0.08, 6);
    return { block, gus, gusCap, foot, bolt };
  }, []);
  const red = useMemo(() => new THREE.MeshPhysicalMaterial({ color: IR_RED, metalness: 0.25, roughness: 0.45, clearcoat: 0.4 }), []);
  const blockMats = plain ? red : [red, red, red, red, M.hatch, red];
  const br = bracketMat ?? M.ironDark;
  return (
    <group>
      <mesh geometry={g.block} material={blockMats} castShadow receiveShadow />
      <mesh geometry={g.gus} material={br} castShadow />
      {!plain && <mesh geometry={g.gusCap} material={M.hatch} position={[0, 0, 0.0005]} />}
      <mesh geometry={g.foot} material={br} castShadow />
      {[-0.38, -0.5].map((y) => (
        <mesh key={y} geometry={g.bolt} material={M.iron} position={[0.07, y, -0.08]} rotation={[0, 0, Math.PI / 2]} />
      ))}
    </group>
  );
};

export const CutawayWorld: React.FC<{ lf: number }> = ({ lf }) => {
  const c = cutCompAt(lf);
  const face = opposingFaceAt(lf);
  const cam = cutCamAt(lf);
  // the opposing (next coach's) buffer: solid, points −x, its face at `face`
  const oppBase = face + (BUF_LEN - c);
  return (
    <>
      <Env background={false} envIntensity={0.7} studio />
      <CameraRig {...cam} />
      <hemisphereLight args={["#ffffff", "#b8b0a2", 0.9]} />
      <directionalLight position={[-1.5, 2.5, 3]} intensity={2.6} color="#fff4e6" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0003} />
      <directionalLight position={[2.5, 0.5, -2]} intensity={1.6} color="#dfe8ff" />
      <Headstock />
      <group rotation={[0, 0, -Math.PI / 2]}>
        <SideBuffer comp={c} mode="cut" />
      </group>
      <group position={[oppBase, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
        <SideBuffer comp={c} />
      </group>
    </>
  );
};

/** label anchors in cutaway world space (x along buffer) */
export const cutAnchors = (lf: number) => {
  const c = cutCompAt(lf);
  return {
    rod: [-0.07 - c, 0.0, 0.02] as [number, number, number],
    spring: [0.27 - c * 0.45, 0.075, 0.03] as [number, number, number],
    cylinder: [0.3, -0.13, 0.0] as [number, number, number],
    bracket: [0.06, -0.32, 0.0] as [number, number, number],
    head: [BUF_LEN - c, 0.24, 0] as [number, number, number],
  };
};
