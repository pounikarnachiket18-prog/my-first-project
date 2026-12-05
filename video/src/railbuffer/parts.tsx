import React, { useMemo } from "react";
import * as THREE from "three";
import { M, coachSideTex, locoFrontTex, locoSideTex } from "./tex";
import { BUF_H, BUF_Z, GAUGE } from "./timeline";

type V2 = [number, number];
const v2 = (p: V2[]) => p.map(([r, y]) => new THREE.Vector2(r, y));

// ============ SIDE BUFFER ============
// Built along local +Y (headstock face at y=0). Parent rotates it to point
// along the track. `cut` = half-section for the cutaway (cut plane z=0, facing +z).
export const CASING: V2[] = [[0.11, 0.035], [0.19, 0.035], [0.19, 0.07], [0.13, 0.1], [0.13, 0.4], [0.14, 0.405], [0.14, 0.43], [0.106, 0.43], [0.106, 0.4], [0.11, 0.395], [0.11, 0.035]];
export const PLUNGER: V2[] = [[0.092, 0.16], [0.105, 0.16], [0.105, 0.595], [0.235, 0.595], [0.235, 0.625], [0.215, 0.64], [0.13, 0.651], [0.0, 0.655], [0.0, 0.58], [0.092, 0.58], [0.092, 0.16]];

export class Helix extends THREE.Curve<THREE.Vector3> {
  constructor(private R: number, private y0: number, private len: number, private turns: number) {
    super();
  }
  getPoint(t: number, target = new THREE.Vector3()) {
    // closed, ground ends: first/last half turn flatten
    const a = t * this.turns * Math.PI * 2;
    const e = 0.5 / this.turns;
    let u = t;
    if (t < e) u = (t / e) * e * 0.35;
    else if (t > 1 - e) u = 1 - ((1 - t) / e) * e * 0.35;
    else u = e * 0.35 + ((t - e) / (1 - 2 * e)) * (1 - e * 0.7);
    return target.set(this.R * Math.cos(a), this.y0 + u * this.len, this.R * Math.sin(a));
  }
}

export const lathe = (pts: V2[], cut: boolean, seg = 48) =>
  cut ? new THREE.LatheGeometry(v2(pts), seg / 2, Math.PI / 2, Math.PI) : new THREE.LatheGeometry(v2(pts), seg);

export const capGeo = (pts: V2[]) => {
  // section face: profile on +r side and mirrored on −r side, lying in z=0
  const right = new THREE.Shape(v2(pts));
  const left = new THREE.Shape(v2(pts.map(([r, y]) => [-r, y] as V2)));
  return new THREE.ShapeGeometry([right, left]);
};

export type BufferMode = "solid" | "ghost" | "cut";

export const SideBuffer: React.FC<{ comp: number; mode?: BufferMode; ghostOpacity?: number; showPlate?: boolean }> = ({
  comp,
  mode = "solid",
  ghostOpacity = 1,
  showPlate = true,
}) => {
  const cut = mode === "cut";
  const geo = useMemo(
    () => ({
      casing: lathe(CASING, cut),
      plunger: lathe(PLUNGER, cut),
      casingCap: cut ? capGeo(CASING) : null,
      plungerCap: cut ? capGeo(PLUNGER) : null,
      rod: new THREE.CylinderGeometry(0.028, 0.028, 0.7, 20),
      plate: new THREE.BoxGeometry(0.5, 0.035, cut ? 0.25 : 0.5),
      bolt: new THREE.CylinderGeometry(0.024, 0.024, 0.05, 6),
    }),
    [cut],
  );
  const springLen = 0.58 - comp - 0.035;
  const spring = useMemo(() => new THREE.TubeGeometry(new Helix(0.068, 0.035, springLen, 8.5), 420, 0.0145, 10), [Math.round(springLen * 2000)]);

  const ghost = mode === "ghost";
  const mat = (m: THREE.Material) => (ghost ? M.ghostWire : m);
  const sh = { castShadow: !ghost, receiveShadow: !ghost };
  const plateMat = cut ? [M.ironDark, M.ironDark, M.ironDark, M.ironDark, M.hatch, M.ironDark] : M.ironDark;
  const body = (
    <>
      {showPlate && (
        <mesh geometry={geo.plate} material={ghost ? M.ghostWire : plateMat} position={[0, 0.0175, cut ? -0.125 : 0]} {...sh} />
      )}
      {showPlate &&
        [[-0.19, -0.19], [0.19, -0.19], [-0.19, 0.19], [0.19, 0.19]]
          .filter(([, z]) => !cut || z < 0)
          .map(([x, z], i) => <mesh key={i} geometry={geo.bolt} material={mat(M.iron)} position={[x, 0.045, z]} {...sh} />)}
      <mesh geometry={geo.casing} material={mat(M.iron)} {...sh} />
      {geo.casingCap && <mesh geometry={geo.casingCap} material={M.hatch} position={[0, 0, 0.0005]} />}
      <group position={[0, -comp, 0]}>
        <mesh geometry={geo.plunger} material={mat(M.bufferHead)} {...sh} />
        {geo.plungerCap && <mesh geometry={geo.plungerCap} material={M.hatch} position={[0, 0, 0.0006]} />}
        {/* piston rod: fixed to the head, slides back through the base */}
        <mesh geometry={geo.rod} material={mat(M.steel)} position={[0, 0.58 - 0.35, 0]} {...sh} />
      </group>
      <mesh geometry={spring} material={mat(M.spring)} {...sh} />
    </>
  );
  if (!ghost) return body;
  return (
    <group>
      <group renderOrder={10}>{body}</group>
      <group renderOrder={11}>
        <mesh geometry={geo.casing} material={M.ghostFill} renderOrder={11} />
        <mesh geometry={geo.plunger} material={M.ghostFill} position={[0, -comp, 0]} renderOrder={11} />
      </group>
      <GhostOpacity value={ghostOpacity} />
    </group>
  );
};
const GhostOpacity: React.FC<{ value: number }> = ({ value }) => {
  M.ghostWire.opacity = 0.85 * value;
  M.ghostFill.opacity = 0.28 * value;
  return null;
};

/** buffer pair (+ headstock beam) at one end of a vehicle. dir=+1 points +x */
export const BufferEnd: React.FC<{ x: number; dir: 1 | -1; comp: number; ghost?: number; width?: number; bufScale?: number }> = ({ x, dir, comp, ghost = 0, width = 2.9, bufScale = 1 }) => {
  const rot: [number, number, number] = [0, 0, dir === 1 ? -Math.PI / 2 : Math.PI / 2];
  const beam = useMemo(() => new THREE.BoxGeometry(0.22, 0.34, width), [width]);
  const hook = useMemo(() => new THREE.BoxGeometry(0.42, 0.09, 0.14), []);
  return (
    <group position={[x, 0, 0]}>
      <mesh geometry={beam} material={M.redDark} position={[-dir * 0.11, BUF_H, 0]} castShadow receiveShadow />
      {[-BUF_Z, BUF_Z].map((z) => (
        <group key={z} position={[0, BUF_H, z]} rotation={rot} scale={[bufScale, bufScale, bufScale]} visible={bufScale > 0.001}>
          <SideBuffer comp={comp} />
          {ghost > 0.01 && <SideBuffer comp={comp} mode="ghost" ghostOpacity={ghost} />}
        </group>
      ))}
      {/* draw hook of the screw coupling */}
      <mesh geometry={hook} material={M.iron} position={[dir * 0.2, BUF_H - 0.02, 0]} castShadow />
    </group>
  );
};

/** screw coupling hanging between two hooks */
export const ScrewCoupling: React.FC<{ x0: number; x1: number; droop?: number }> = ({ x0, x1, droop = 0 }) => {
  const len = Math.abs(x1 - x0);
  const mid = (x0 + x1) / 2;
  const link = useMemo(() => new THREE.TorusGeometry(0.11, 0.022, 10, 24), []);
  const screw = useMemo(() => new THREE.CylinderGeometry(0.03, 0.03, 0.42, 12), []);
  const lever = useMemo(() => new THREE.CylinderGeometry(0.014, 0.014, 0.4, 8), []);
  return (
    <group position={[mid, BUF_H - 0.1 - droop * 0.25, 0]} rotation={[droop * 0.6, 0, droop * 0.35]}>
      <mesh geometry={link} material={M.iron} position={[-len / 2 + 0.38, 0, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1.6, 1, 1]} castShadow />
      <mesh geometry={link} material={M.iron} position={[len / 2 - 0.38, 0, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1.6, 1, 1]} castShadow />
      <mesh geometry={screw} material={M.steel} rotation={[0, 0, Math.PI / 2]} castShadow />
      <mesh geometry={lever} material={M.iron} position={[0, -0.18, 0]} castShadow />
    </group>
  );
};

// ============ WHEELSETS / BOGIES ============
const WHEEL_R = 0.457;
const WHEEL_PROFILE: V2[] = [
  [0.09, -0.07], [0.3, -0.06], [0.33, -0.065], [WHEEL_R - 0.03, -0.065], [WHEEL_R, -0.065], [WHEEL_R, 0.035], [WHEEL_R + 0.03, 0.045], [WHEEL_R + 0.03, 0.065], [WHEEL_R - 0.03, 0.07], [0.33, 0.06], [0.3, 0.05], [0.09, 0.06],
];
const wheelGeo = () => new THREE.LatheGeometry(v2(WHEEL_PROFILE), 40);

export const Wheelset: React.FC<{ angle: number }> = ({ angle }) => {
  const g = useMemo(
    () => ({
      wheel: wheelGeo(),
      axle: new THREE.CylinderGeometry(0.085, 0.085, GAUGE + 0.5, 16),
      hub: new THREE.CylinderGeometry(0.13, 0.13, 0.16, 16),
      spoke: new THREE.BoxGeometry(0.05, 0.02, 0.55),
      box: new THREE.BoxGeometry(0.34, 0.3, 0.24),
    }),
    [],
  );
  const half = GAUGE / 2 + 0.035;
  return (
    <group position={[0, WHEEL_R, 0]}>
      <group rotation={[0, 0, -angle]}>
        <mesh geometry={g.axle} material={M.ironDark} rotation={[Math.PI / 2, 0, 0]} castShadow />
        {[-1, 1].map((s) => (
          <group key={s} position={[0, 0, s * half]} rotation={[s * Math.PI / 2, 0, 0]}>
            <mesh geometry={g.wheel} material={M.wheel} castShadow receiveShadow />
            <mesh geometry={g.hub} material={M.iron} castShadow />
            {/* index marks make rotation readable */}
            <mesh geometry={g.spoke} material={M.ironDark} position={[0, -0.075 * s, 0]} />
            <mesh geometry={g.spoke} material={M.ironDark} position={[0, -0.075 * s, 0]} rotation={[0, Math.PI / 2, 0]} />
          </group>
        ))}
      </group>
      {[-1, 1].map((s) => (
        <mesh key={s} geometry={g.box} material={M.ironDark} position={[0, 0, s * (half + 0.28)]} castShadow />
      ))}
    </group>
  );
};

const coilGeo = () => new THREE.TubeGeometry(new Helix(0.08, 0, 0.32, 5), 160, 0.016, 8);

export const Bogie: React.FC<{ x: number; axles: number; spacing: number; angle: number }> = ({ x, axles, spacing, angle }) => {
  const len = spacing * (axles - 1) + 1.5;
  const g = useMemo(
    () => ({
      side: new THREE.BoxGeometry(len, 0.26, 0.14),
      transom: new THREE.BoxGeometry(0.3, 0.22, 2.4),
      coil: coilGeo(),
      cyl: new THREE.CylinderGeometry(0.11, 0.11, 0.3, 14),
      bolster: new THREE.BoxGeometry(0.5, 0.2, 2.7),
      brake: new THREE.BoxGeometry(0.07, 0.3, 0.11),
      hanger: new THREE.BoxGeometry(0.04, 0.32, 0.04),
      damper: new THREE.CylinderGeometry(0.045, 0.045, 0.42, 12),
      damperRod: new THREE.CylinderGeometry(0.018, 0.018, 0.2, 8),
    }),
    [len],
  );
  const zSide = GAUGE / 2 + 0.33;
  return (
    <group position={[x, 0, 0]}>
      {Array.from({ length: axles }, (_, i) => (
        <group key={i} position={[(i - (axles - 1) / 2) * spacing, 0, 0]}>
          <Wheelset angle={angle + i * 0.7} />
          {[-1, 1].map((s) => (
            <group key={s}>
              <mesh geometry={g.coil} material={M.spring} position={[0.2, 0.62, s * zSide]} castShadow />
              <mesh geometry={g.coil} material={M.spring} position={[-0.2, 0.62, s * zSide]} castShadow />
              {/* tread brake blocks on hangers, either side of the wheel */}
              {[-1, 1].map((d) => (
                <group key={d} position={[d * (0.457 + 0.05), 0.457, s * (GAUGE / 2 + 0.035)]}>
                  <mesh geometry={g.brake} material={M.brake} castShadow />
                  <mesh geometry={g.hanger} material={M.ironDark} position={[d * 0.02, 0.3, 0]} castShadow />
                </group>
              ))}
            </group>
          ))}
        </group>
      ))}
      {[-1, 1].map((s) => (
        <mesh key={s} geometry={g.side} material={M.under} position={[0, 1.02, s * zSide]} castShadow receiveShadow />
      ))}
      {[-0.55, 0.55].map((dx) => (
        <mesh key={dx} geometry={g.transom} material={M.under} position={[dx, 0.98, 0]} castShadow />
      ))}
      <mesh geometry={g.bolster} material={M.under} position={[0, 1.18, 0]} castShadow />
      {/* vertical dampers between bolster and side frame */}
      {[-1, 1].map((s) => (
        <group key={"d" + s} position={[0.32, 0.86, s * (zSide + 0.12)]} rotation={[0, 0, 0.12]}>
          <mesh geometry={g.damper} material={M.ironDark} castShadow />
          <mesh geometry={g.damperRod} material={M.steel} position={[0, 0.28, 0]} />
        </group>
      ))}
      {[-1, 1].map((s) => (
        <mesh key={s} geometry={g.cyl} material={M.ironDark} position={[0, 0.95, s * (zSide - 0.25)]} rotation={[0, 0, Math.PI / 2]} castShadow />
      ))}
    </group>
  );
};

// ============ COACH ============
const BODY_W = 3.25;
const bodyGeo = (L: number) => {
  const s = new THREE.Shape();
  const w = BODY_W / 2;
  s.moveTo(-w, 1.3);
  s.lineTo(w, 1.3);
  s.lineTo(w, 3.75);
  s.quadraticCurveTo(w, 4.08, 0, 4.12);
  s.quadraticCurveTo(-w, 4.08, -w, 3.75);
  s.lineTo(-w, 1.3);
  const g = new THREE.ExtrudeGeometry(s, { depth: L, bevelEnabled: false, curveSegments: 12 });
  g.translate(0, 0, -L / 2);
  g.rotateY(Math.PI / 2);
  return g;
};

const roofGeo = (L: number) => {
  const w = BODY_W / 2 + 0.012;
  const s = new THREE.Shape();
  s.moveTo(w, 3.7);
  s.quadraticCurveTo(w, 4.095, 0, 4.135);
  s.quadraticCurveTo(-w, 4.095, -w, 3.7);
  s.lineTo(-w + 0.02, 3.7);
  s.quadraticCurveTo(-w + 0.02, 4.06, 0, 4.1);
  s.quadraticCurveTo(w - 0.02, 4.06, w - 0.02, 3.7);
  s.lineTo(w, 3.7);
  const g = new THREE.ExtrudeGeometry(s, { depth: L + 0.02, bevelEnabled: false, curveSegments: 14 });
  g.translate(0, 0, -(L + 0.02) / 2);
  g.rotateY(Math.PI / 2);
  return g;
};

export const Coach: React.FC<{ x: number; L: number; num: string; angle: number; compFront: number; compRear: number; ghost?: number; sway?: number; bufScale?: number }> = ({
  x, L, num, angle, compFront, compRear, ghost = 0, sway = 0, bufScale = 1,
}) => {
  const g = useMemo(
    () => ({
      body: bodyGeo(L),
      roof: roofGeo(L),
      side: new THREE.PlaneGeometry(L - 0.1, 2.45),
      roofStrip: new THREE.BoxGeometry(L, 0.06, BODY_W + 0.04),
      vent: new THREE.CylinderGeometry(0.16, 0.24, 0.16, 16),
      sole: new THREE.BoxGeometry(L, 0.32, 2.9),
      tank: new THREE.CylinderGeometry(0.45, 0.45, 3.2, 20),
      box: new THREE.BoxGeometry(1.4, 0.6, 0.9),
      bellows: new THREE.BoxGeometry(0.22, 2.3, 1.2),
      handle: new THREE.CylinderGeometry(0.018, 0.018, 1.1, 8),
      step: new THREE.BoxGeometry(0.4, 0.04, 0.5),
    }),
    [L],
  );
  const tex = coachSideTex(num);
  const sideMat = useMemo(() => new THREE.MeshPhysicalMaterial({ map: tex, metalness: 0.25, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.3 }), [tex]);
  return (
    <group position={[x, 0, 0]}>
      <Bogie x={L / 2 - 3.6} axles={2} spacing={2.9} angle={angle} />
      <Bogie x={-L / 2 + 3.6} axles={2} spacing={2.9} angle={angle + 1.3} />
      <group rotation={[sway * 0.4, 0, sway]} position={[0, 0, 0]}>
        <mesh geometry={g.body} material={M.red} castShadow receiveShadow />
        <mesh geometry={g.roof} material={M.roof} castShadow receiveShadow />
        <mesh geometry={g.side} material={sideMat} position={[0, 2.525, BODY_W / 2 + 0.004]} receiveShadow />
        <mesh geometry={g.side} material={sideMat} position={[0, 2.525, -BODY_W / 2 - 0.004]} rotation={[0, Math.PI, 0]} />
        <mesh geometry={g.sole} material={M.under} position={[0, 1.2, 0]} castShadow receiveShadow />
        {Array.from({ length: 8 }, (_, i) => (
          <mesh key={i} geometry={g.vent} material={M.roof} position={[-L / 2 + 2 + i * ((L - 4) / 7), 4.17, 0]} castShadow />
        ))}
        <mesh geometry={g.tank} material={M.ironDark} position={[-2.5, 0.75 + 0.2, 0.3]} rotation={[0, 0, Math.PI / 2]} castShadow />
        <mesh geometry={g.box} material={M.under} position={[2.6, 0.82, 0.6]} castShadow />
        <mesh geometry={g.box} material={M.under} position={[4.3, 0.82, -0.5]} castShadow />
        {[-1, 1].map((d) => (
          <group key={d}>
            <mesh geometry={g.bellows} material={M.rubber} position={[d * (L / 2 + 0.1), 2.55, 0]} castShadow />
            {[-1.45, 1.45].map((z) => (
              <mesh key={z} geometry={g.handle} material={M.alu} position={[d * (L / 2 + 0.05), 2.1, z]} castShadow />
            ))}
            {[-1.25, 1.25].map((z) => (
              <mesh key={z} geometry={g.step} material={M.iron} position={[d * (L / 2 - 0.4), 0.95, z * 1.15]} castShadow />
            ))}
          </group>
        ))}
      </group>
      <BufferEnd x={L / 2} dir={1} comp={compFront} ghost={ghost} bufScale={bufScale} />
      <BufferEnd x={-L / 2} dir={-1} comp={compRear} ghost={ghost} bufScale={bufScale} />
    </group>
  );
};

// ============ LOCOMOTIVE (WAP-7-style, after the user's reference) ============
const locoBodyGeo = (L: number) => {
  // side profile (x along length, y up), near-vertical cab ends, extruded across the width
  const h = L / 2;
  const s = new THREE.Shape();
  s.moveTo(-h, 1.3);
  s.lineTo(h, 1.3);
  s.lineTo(h, 3.88);
  s.lineTo(h - 0.18, 4.02);
  s.lineTo(-h + 0.18, 4.02);
  s.lineTo(-h, 3.88);
  s.lineTo(-h, 1.3);
  const g = new THREE.ExtrudeGeometry(s, { depth: 3.05, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3 });
  g.translate(0, 0, -3.05 / 2);
  return g;
};

export const Loco: React.FC<{ x: number; L: number; angle: number; comp: number; ghost?: number; bufScale?: number }> = ({ x, L, angle, comp, ghost = 0, bufScale = 1 }) => {
  const g = useMemo(
    () => ({
      body: locoBodyGeo(L),
      side: new THREE.PlaneGeometry(L - 0.2, 2.6),
      front: new THREE.PlaneGeometry(3.05, 2.6),
      lamp: new THREE.CircleGeometry(0.13, 24),
      lampRing: new THREE.TorusGeometry(0.15, 0.03, 8, 24),
      topLamp: new THREE.CylinderGeometry(0.17, 0.2, 0.22, 20),
      marker: new THREE.BoxGeometry(0.03, 0.12, 0.1),
      sole: new THREE.BoxGeometry(L, 0.36, 2.95),
      pilot: new THREE.BoxGeometry(0.35, 0.6, 2.8),
      panArm: new THREE.CylinderGeometry(0.025, 0.025, 1.5, 6),
      panHead: new THREE.BoxGeometry(0.1, 0.05, 1.7),
      ins: new THREE.CylinderGeometry(0.07, 0.07, 0.3, 10),
      roofBox: new THREE.BoxGeometry(L - 1.2, 0.12, 2.6),
      roofEq: new THREE.BoxGeometry(2.6, 0.32, 1.4),
    }),
    [L],
  );
  const sideMat = useMemo(() => new THREE.MeshPhysicalMaterial({ map: locoSideTex(), metalness: 0.25, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.25 }), []);
  const frontMat = useMemo(() => new THREE.MeshPhysicalMaterial({ map: locoFrontTex(), metalness: 0.25, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.25 }), []);
  const h = L / 2;
  // single-arm pantograph
  const pan = (px: number, dir: 1 | -1) => (
    <group position={[px, 4.18, 0]}>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh geometry={g.ins} material={M.alu} position={[s * 0.6, -0.05, 0.6]} />
          <mesh geometry={g.ins} material={M.alu} position={[s * 0.6, -0.05, -0.6]} />
        </group>
      ))}
      <mesh geometry={g.panArm} material={M.alu} position={[dir * 0.55, 0.35, 0]} rotation={[0, 0, dir * 1.1]} />
      <mesh geometry={g.panArm} material={M.alu} position={[dir * 0.45, 0.95, 0]} rotation={[0, 0, -dir * 1.0]} />
      <mesh geometry={g.panHead} material={M.ironDark} position={[-dir * 0.15, 1.32, 0]} />
    </group>
  );
  return (
    <group position={[x, 0, 0]}>
      {[-1, 1].map((s) => (
        <Bogie key={s} x={s * 6.0} axles={3} spacing={1.9} angle={angle + s} />
      ))}
      <mesh geometry={g.body} material={M.red} castShadow receiveShadow />
      <mesh geometry={g.roofBox} material={M.roof} position={[0, 4.09, 0]} castShadow receiveShadow />
      <mesh geometry={g.roofEq} material={M.roof} position={[0, 4.3, 0]} castShadow />
      <mesh geometry={g.side} material={sideMat} position={[0, 2.6, 1.578]} />
      <mesh geometry={g.side} material={sideMat} position={[0, 2.6, -1.578]} rotation={[0, Math.PI, 0]} />
      {[-1, 1].map((d) => (
        <group key={d} position={[d * (h + 0.053), 0, 0]} rotation={[0, d * Math.PI / 2, 0]}>
          <mesh geometry={g.front} material={frontMat} position={[0, 2.6, 0]} />
          {[-0.95, 0.95].map((z) => (
            <group key={z} position={[z, 1.86, 0.02]}>
              <mesh geometry={g.lamp} material={d === 1 ? M.headlight : M.marker} />
              <mesh geometry={g.lampRing} material={M.alu} />
            </group>
          ))}
          {[-1.125, 1.125].map((z) => (
            <mesh key={z} geometry={g.marker} material={M.marker} position={[z, 2.8, 0.02]} rotation={[0, Math.PI / 2, 0]} />
          ))}
        </group>
      ))}
      {/* big roof headlight above the destination board */}
      <mesh geometry={g.topLamp} material={M.alu} position={[h - 0.12, 4.15, 0]} rotation={[0, 0, Math.PI / 2]} />
      <mesh geometry={g.lamp} material={M.headlight} position={[h - 0.005, 4.15, 0]} rotation={[0, Math.PI / 2, 0]} />
      <mesh geometry={g.sole} material={M.under} position={[0, 1.18, 0]} castShadow />
      <mesh geometry={g.pilot} material={M.iron} position={[h + 0.12, 0.6, 0]} castShadow />
      {pan(h - 4.5, 1)}
      {pan(-h + 4.5, -1)}
      <BufferEnd x={h} dir={1} comp={0.012} />
      <BufferEnd x={-h} dir={-1} comp={comp} ghost={ghost} bufScale={bufScale} />
    </group>
  );
};
