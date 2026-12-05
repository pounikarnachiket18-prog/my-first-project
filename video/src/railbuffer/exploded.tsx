// Studio scenes for the 40 s cut:
//  • EXPLODE — match-cut from the gap into a sectioned buffer, which turns
//    upright (portrait-friendly), explodes along its axis part by part,
//    reassembles, and is pressed twice by the next coach's buffer.
//  • HERO    — dark product shot of a complete buffer under the end card.
// Everything is a pure function of the local frame L (no useFrame).
import React, { useMemo } from "react";
import * as THREE from "three";
import { CASING, PLUNGER, Helix, SideBuffer, capGeo, lathe } from "./parts";
import { Headstock } from "./cutaway";
import { CameraRig, Env } from "./world";
import { M, IR_RED } from "./tex";
import { BUF_LEN, easeInOut, smooth } from "./timeline";

export const EX_LEN = 234; // frames (676 → 910)
type V3 = [number, number, number];

const io = (L: number, a: number, len: number) => easeInOut((L - a) / len);
/** ease-out with a small overshoot, for parts sliding apart */
const backOut = (L: number, a: number, len: number) => {
  const t = Math.min(1, Math.max(0, (L - a) / len));
  const c1 = 1.25, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};
/** press / hold / release cycle → 0…1 */
const cycle = (L: number, a: number, press: number, hold: number, rel: number) => {
  const x = L - a;
  if (x < 0 || x > press + hold + rel) return 0;
  if (x < press) return easeInOut(x / press);
  if (x < press + hold) return 1;
  return 1 - easeInOut((x - press - hold) / rel);
};

export const COMP_MAX = 0.115;
/** label reveal frames (local) */
export const EX_AT = { title: 30, rod: 70, spring: 80, cylinder: 90, bracket: 100, labelsOut: 138, demo: 172 };

export const exState = (L: number) => {
  const rot = (Math.PI / 2) * io(L, 8, 36);
  const out = (a: number) => backOut(L, a, 26) - io(L, 142, 24);
  const eHead = 0.34 * out(50);
  const eSpring = 0.17 * out(58);
  const eBase = 0.2 * out(66);
  const comp = COMP_MAX * Math.max(cycle(L, 178, 14, 6, 16), 0.85 * cycle(L, 212, 10, 2, 12));
  // the next coach's buffer: retreats while we look inside, returns for the demo
  const opp = 1.9 * io(L, 10, 28) * (1 - io(L, 156, 20));
  const gap = 0.04 * (1 - Math.min(1, comp / 0.02)) * smooth((L - 160) / 10);
  const pulse = (at: number) => smooth((L - at) / 8) * (1 - 0.7 * smooth((L - at - 24) / 14)) * (1 - smooth((L - EX_AT.labelsOut) / 12));
  return {
    rot,
    eHead,
    eSpring,
    eBase,
    comp,
    oppFace: BUF_LEN - comp + gap + opp,
    hl: { rod: pulse(EX_AT.rod), spring: pulse(EX_AT.spring), cylinder: pulse(EX_AT.cylinder), bracket: pulse(EX_AT.bracket) },
    glow: comp / COMP_MAX,
  };
};

/** camera: starts on the buffer contact (matches the end of the push-in), pulls back and orbits */
export const exCam = (L: number) => {
  const orbit = (th: number, R: number, h: number, ty: number, fov: number) => ({ pos: [R * Math.sin(th), ty + h, R * Math.cos(th)] as V3, tgt: [0, ty, 0] as V3, fov });
  const lerpCam = (a: ReturnType<typeof orbit>, b: ReturnType<typeof orbit>, t: number) => ({
    pos: a.pos.map((v, i) => v + (b.pos[i] - v) * t) as V3,
    tgt: a.tgt.map((v, i) => v + (b.tgt[i] - v) * t) as V3,
    fov: a.fov + (b.fov - a.fov) * t,
  });
  const start = { pos: [BUF_LEN, 0.045, 0.62] as V3, tgt: [BUF_LEN, 0, 0] as V3, fov: 40 };
  const th = -0.34 + 0.62 * io(L, 44, 96) - 0.16 * io(L, 140, 36);
  // wide enough for the exploded stack + its labels; eases in for the spring demo
  const R = 3.45 + 0.12 * io(L, 44, 96) - 0.62 * io(L, 140, 36) - 0.12 * io(L, 176, 58);
  const ty = 0.42 + 0.12 * io(L, 140, 36);
  const o = orbit(th, R, 0.34 - 0.1 * io(L, 140, 36), ty, 36);
  return lerpCam(start, o, io(L, 2, 42));
};

/** world position of a point given in the horizontal assembly frame, after the upright turn */
export const exToWorld = (p: V3, rot: number): V3 => [p[0] * Math.cos(rot) - p[1] * Math.sin(rot), p[0] * Math.sin(rot) + p[1] * Math.cos(rot), p[2]];

export const exAnchors = (L: number) => {
  const s = exState(L);
  const c = s.comp;
  const a = {
    rod: [0.5 + 0.55 * s.eHead - c, 0.0, 0.03] as V3,
    spring: [0.26 + s.eSpring - c * 0.45, 0.07, 0.04] as V3,
    cylinder: [0.32, -0.13, 0.0] as V3,
    bracket: [0.05 - s.eBase, -0.33, 0.0] as V3,
    head: [BUF_LEN - c + s.eHead, 0.0, 0.0] as V3,
  };
  return Object.fromEntries(Object.entries(a).map(([k, v]) => [k, exToWorld(v, s.rot)])) as Record<keyof typeof a, V3>;
};

/** highlight-able clone of a shared material */
const useHl = (base: THREE.Material, color = "#ff3b2e") =>
  useMemo(() => {
    const m = (base as THREE.MeshStandardMaterial).clone();
    m.emissive = new THREE.Color(color);
    m.emissiveIntensity = 0;
    return m;
  }, [base, color]);

/** sectioned buffer whose parts can be separated along the axis (built along +Y like SideBuffer) */
const ExplodedBuffer: React.FC<{ comp: number; eHead: number; eSpring: number; hl: ReturnType<typeof exState>["hl"]; glow: number }> = ({ comp, eHead, eSpring, hl, glow }) => {
  const geo = useMemo(
    () => ({
      casing: lathe(CASING, true),
      plunger: lathe(PLUNGER, true),
      casingCap: capGeo(CASING),
      plungerCap: capGeo(PLUNGER),
      rod: new THREE.CylinderGeometry(0.028, 0.028, 0.7, 24),
      plate: new THREE.BoxGeometry(0.5, 0.035, 0.25),
      bolt: new THREE.CylinderGeometry(0.024, 0.024, 0.05, 6),
    }),
    [],
  );
  const springLen = 0.58 - comp - 0.035;
  const spring = useMemo(() => new THREE.TubeGeometry(new Helix(0.068, 0.035, springLen, 8.5), 420, 0.0145, 12), [Math.round(springLen * 2000)]);
  const casingMat = useHl(M.iron);
  const headMat = useHl(M.bufferHead);
  const rodMat = useHl(M.steel);
  const springMat = useHl(M.spring, "#ff5a1f");
  casingMat.emissiveIntensity = 0.55 * hl.cylinder;
  rodMat.emissiveIntensity = 0.5 * hl.rod;
  headMat.emissiveIntensity = 0.25 * hl.rod;
  // the spring glows with the energy it is storing (and when its label lands)
  springMat.emissiveIntensity = Math.max(0.6 * hl.spring, 1.4 * glow);
  const plateMat = [M.ironDark, M.ironDark, M.ironDark, M.ironDark, M.hatch, M.ironDark];
  return (
    <>
      <mesh geometry={geo.plate} material={plateMat} position={[0, 0.0175, -0.125]} castShadow receiveShadow />
      {[[-0.19, -0.19], [0.19, -0.19]].map(([x, z], i) => (
        <mesh key={i} geometry={geo.bolt} material={M.iron} position={[x, 0.045, z]} castShadow />
      ))}
      <mesh geometry={geo.casing} material={casingMat} castShadow receiveShadow />
      <mesh geometry={geo.casingCap} material={M.hatch} position={[0, 0, 0.0005]} />
      <group position={[0, eHead - comp, 0]}>
        <mesh geometry={geo.plunger} material={headMat} castShadow receiveShadow />
        <mesh geometry={geo.plungerCap} material={M.hatch} position={[0, 0, 0.0006]} />
        <mesh geometry={geo.rod} material={rodMat} position={[0, 0.58 - 0.35, 0]} castShadow />
      </group>
      <mesh geometry={spring} material={springMat} position={[0, eSpring, 0]} castShadow />
    </>
  );
};

const StudioLights: React.FC<{ redRim?: number }> = ({ redRim = 2.2 }) => (
  <>
    <hemisphereLight args={["#9aa6b8", "#1b1612", 0.35]} />
    <directionalLight position={[-2, 3, 3]} intensity={3.0} color="#ffe8cc" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0003} />
    <directionalLight position={[2.6, 1.4, -2.8]} intensity={3.2} color="#bcd6ff" />
    <directionalLight position={[-3, -0.6, -2]} intensity={redRim} color="#ff3a2e" />
    <pointLight position={[0.6, 0.9, 1.6]} intensity={2.2} distance={6} decay={1.5} color="#fff1e0" />
  </>
);

export const ExplodeWorld: React.FC<{ L: number }> = ({ L }) => {
  const s = exState(L);
  const cam = exCam(L);
  const bracketMat = useHl(M.ironDark);
  bracketMat.emissiveIntensity = 0.6 * s.hl.bracket;
  // opposing (next coach's) buffer: solid, pointing −x, its face at oppFace
  const oppBase = s.oppFace + (BUF_LEN - s.comp);
  return (
    <>
      <Env background={false} envIntensity={0.45} studio />
      <CameraRig {...cam} />
      <StudioLights />
      <group rotation={[0, 0, s.rot]}>
        <group position={[-s.eBase, 0, 0]}>
          <Headstock bracketMat={bracketMat} />
        </group>
        <group rotation={[0, 0, -Math.PI / 2]}>
          <ExplodedBuffer comp={s.comp} eHead={s.eHead} eSpring={s.eSpring} hl={s.hl} glow={s.glow} />
        </group>
        <group position={[oppBase, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
          <SideBuffer comp={s.comp} />
        </group>
      </group>
    </>
  );
};

// ---------------- HERO (end card) ----------------
export const heroCam = (L: number, len = 126) => {
  // buffer sits in the upper half, above the wordmark
  const th = 0.55 - 0.5 * easeInOut(L / len);
  const R = 4.4 - 0.25 * easeInOut(L / len);
  const ty = 0.06;
  return { pos: [R * Math.sin(th), ty + 0.5, R * Math.cos(th)] as V3, tgt: [0, ty, 0] as V3, fov: 36 };
};
/** one firm press when the title lands */
export const heroComp = (L: number) => COMP_MAX * 0.8 * cycle(L, 22, 6, 3, 18);

export const HeroWorld: React.FC<{ L: number; len?: number; comp?: number }> = ({ L, len = 126, comp }) => {
  const cam = heroCam(L, len);
  const block = useMemo(() => new THREE.BoxGeometry(0.7, 0.2, 0.55), []);
  const red = useMemo(() => new THREE.MeshPhysicalMaterial({ color: IR_RED, metalness: 0.3, roughness: 0.45, clearcoat: 0.4 }), []);
  return (
    <>
      <Env background={false} envIntensity={0.4} studio />
      <CameraRig {...cam} />
      <StudioLights redRim={2.6 + 1.4 * Math.sin(L / 18)} />
      <group position={[0, 0.3, 0]}>
        <mesh geometry={block} material={red} position={[0, -0.1, 0]} castShadow receiveShadow />
        <SideBuffer comp={comp ?? heroComp(L)} />
      </group>
    </>
  );
};
