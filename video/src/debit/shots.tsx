// Premium pass — 14 individually art-directed shots. Same narration beats,
// order and timings as before (see timeline.ts). Each receives its local frame f.
import React from "react";
import * as THREE from "three";
import { AbsoluteFill, Img, interpolate, staticFile } from "remotion";
import { CamRig, Counter, Env, Lights, Plate, eulerQuat, faceQuat, slerp } from "./stage";
import { CHIP_POS, Card, Cassette, CardWriter, Laptop, POS, POS_DIM, Pump, STRIPE_Y } from "./models";
import { Anno, Badge, Bokeh, Brackets, Pill, Ripple, Scan, Tag, Traces } from "./overlays";
import { BankBuilding, Backdrop, DataPath, ExplodedCard, Forecourt, GridFloor, Hub, MagDomains, Packet, PeelStripe, Stream, packetAt, projector } from "./fx";
import { CARD, CARD_NUMBER, CYAN, OK_GREEN, PosState } from "./tex";
import { V3, camAt, easeInOut, easeOut, pulse, ramp, smooth } from "./timeline";
import { HI, IN, MONO } from "./fonts";

type S = { f: number };
const ORANGE = "#ff8a3d";

// ---------------------------------------------------------------- shared geometry helpers
const POS_ROT = -0.55;
const posY = POS_DIM.h / 2;
const yAxis = new THREE.Vector3(0, 1, 0);
const W3 = (p: V3, rot = POS_ROT): V3 => {
  const v = new THREE.Vector3(...p).applyAxisAngle(yAxis, rot);
  return [v.x, v.y, v.z];
};
const qPos = (q: THREE.Quaternion, rot = POS_ROT) => new THREE.Quaternion().setFromAxisAngle(yAxis, rot).multiply(q);
const RAIL_Q = eulerQuat(0, Math.PI / 2, 0);
const railPos = (z: number): V3 => [POS_DIM.w / 2 + 0.45, posY + 2.35 + CARD.h / 2 - 0.9, z];
const DIP_Q = new THREE.Quaternion().setFromAxisAngle(yAxis, -Math.PI / 2).multiply(eulerQuat(-Math.PI / 2, 0, 0));
const dipPos = (inside: number): V3 => [0, posY - 0.25, POS_DIM.l / 2 + CARD.w / 2 - inside];
const swipeZ = (t: number) => 11 - 23 * easeInOut(t);
/** card-local point → world, for a card at p with quaternion q */
const cardPt = (local: V3, p: V3, q: THREE.Quaternion): V3 => {
  const v = new THREE.Vector3(...local).applyQuaternion(q).add(new THREE.Vector3(...p));
  return [v.x, v.y, v.z];
};
const floatAt = (c: V3, to: V3, dist = 38): V3 => {
  const d = new THREE.Vector3(...to).sub(new THREE.Vector3(...c)).normalize().multiplyScalar(dist);
  return [c[0] + d.x, c[1] + d.y, c[2] + d.z];
};
const CHIP_L: V3 = [CHIP_POS[0], CHIP_POS[1], CARD.t / 2];

type CamT = { pos: V3; look: V3; fov?: number };

/** warm kirana-shop counter set: practical orange key, cool rim */
const ShopSet: React.FC<{ cam: CamT; children?: React.ReactNode; screen?: PosState; amount?: string; ghost?: number; pinsGlow?: number }> = ({ cam, children, screen = "amount", amount, ghost = 0, pinsGlow = 0 }) => (
  <Plate bg="#2a1d14">
    <Env intensity={0.55} />
    <Lights focus={[0, 0, 0]} size={28} keyI={2.4} keyColor="#ffd9b0" rim="#7fb2ff" rimI={1.4} />
    <pointLight position={[-30, 25, -40]} intensity={2600} distance={120} decay={2} color="#ff9a4a" />
    <CamRig {...cam} />
    <Counter />
    <POS screen={screen} amount={amount} ghost={ghost} pinsGlow={pinsGlow} position={[0, posY, 0]} rotation={[0, POS_ROT, 0]} />
    {children}
  </Plate>
);

/** colour studio: gradient environment sphere, sculpted key + coloured rim */
const Studio: React.FC<{ cam: CamT; stops: string[]; spot?: string; children: React.ReactNode; rim?: string; keyI?: number }> = ({ cam, stops, spot, children, rim = "#4f8bff", keyI = 2.2 }) => (
  <Plate bg={stops[stops.length - 1]}>
    <Env intensity={0.6} />
    <Lights focus={[0, 0, 0]} size={20} keyI={keyI} rim={rim} rimI={2.2} dir={[-35, 60, 60]} />
    <CamRig {...cam} />
    <Backdrop stops={stops} spot={spot} />
    {children}
  </Plate>
);

// ================================================================= 1 · never swipe (0–3 s)
// low tracking shot along the swipe rail in a warm kirana shop → card rises into a floating technical diagram
export const ShotSwipe: React.FC<S> = ({ f }) => {
  const swipe = ramp(f, 4, 42);
  const z = swipeZ(swipe);
  const rise = smooth((f - 42) / 24);
  const cam = camAt(f, [
    { f: 0, pos: W3([16, posY + 5, 12]), look: W3([4.6, posY + 3, 9]), fov: 34 },
    { f: 42, pos: W3([16, posY + 6, -6]), look: W3([4.6, posY + 3, -9]), fov: 34 },
    { f: 90, pos: [-14, 36, 34], look: [1, 6, 2], fov: 32 },
  ]);
  const float = floatAt(cam.pos, [1, 6, 2], 40);
  const railW = W3(railPos(z));
  const p: V3 = rise > 0 ? [railW[0] + (float[0] - railW[0]) * rise, railW[1] + (float[1] - railW[1]) * rise, railW[2] + (float[2] - railW[2]) * rise] : railW;
  const q = rise > 0 ? slerp(qPos(RAIL_Q), faceQuat(float, cam.pos), rise) : qPos(RAIL_Q);
  const P = projector(cam);
  const lab = ramp(f, 66, 84);
  const corners = [[-CARD.w / 2, CARD.h / 2], [CARD.w / 2, -CARD.h / 2]].map(([x, y]) => P(cardPt([x, y, 0], p, q)));
  return (
    <AbsoluteFill>
      <ShopSet cam={cam} screen="amount">
        <Card position={p} quaternion={q} />
      </ShopSet>
      <Bokeh seed={11} color="#ffb070" drift={f / 90} opacity={0.45 * (1 - rise * 0.5)} />
      <Brackets x={corners[0][0]} y={corners[0][1]} w={corners[1][0] - corners[0][0]} h={corners[1][1] - corners[0][1]} t={lab} color="#ffffff" />
      <Scan x={corners[0][0]} y={corners[0][1]} w={corners[1][0] - corners[0][0]} h={corners[1][1] - corners[0][1]} u={ramp(f, 58, 84)} />
      <Ripple at={P(cardPt([-1.0, 0.45, CARD.t / 2], p, q))} t={ramp(f, 76, 84)} phase={f / 24} r={120} />
      <Anno at={P(cardPt(CHIP_L, p, q))} to={[110, 470]} en="EMV CHIP" hi="चिप" t={ramp(f, 70, 84)} align="left" />
      <Anno at={P(cardPt([-1.0, 0.45, CARD.t / 2], p, q))} to={[960, 430]} en="CONTACTLESS" hi="टैप" t={ramp(f, 74, 88)} align="right" />
    </AbsoluteFill>
  );
};

// ================================================================= 2 · the stripe is the weakest part — basically tape (3–9 s)
// electric-blue studio: card explodes into its layers, the stripe drops out and lands beside a cassette's tape
export const ShotStripe: React.FC<S> = ({ f }) => {
  const orbit = interpolate(f, [0, 180], [0.15, 0.95]);
  const r = 46;
  const cam = { pos: [Math.sin(orbit) * r, 5 + 3 * smooth(f / 180), Math.cos(orbit) * r] as V3, look: [0, -1.6 * ramp(f, 100, 150), 0] as V3, fov: 24 };
  const k = ramp(f, 14, 60) * (1 - 0.65 * ramp(f, 96, 124));
  const drop = -7.2 * ramp(f, 96, 132);
  const cass = ramp(f, 112, 140);
  const P = projector(cam);
  const rotY = Math.PI - 0.2;
  const q = eulerQuat(0, rotY, 0);
  const cp: V3 = [0, 2.2, 0];
  const gap = 1.35 * k;
  const L = (x: number, y: number, z: number) => P(cardPt([x, y, z], cp, q));
  const labT = ramp(f, 44, 62) * (1 - ramp(f, 92, 102));
  return (
    <AbsoluteFill>
      <Studio cam={cam} stops={["#040b22", "#0a2a72", "#1f5be0", "#0b1d4a", "#050a18"]} spot="rgba(120,190,255,0.35)" rim="#ff9a4a">
        <ExplodedCard position={cp} rotation={[0, rotY, 0]} k={k} stripeOut={drop} stripeHot={ramp(f, 30, 50)} />
        {cass > 0.001 && (
          <group position={[1.2 + 14 * (1 - cass), -7.4, 1.6]} rotation={[0, rotY - Math.PI - 0.1, 0]}>
            <Cassette />
          </group>
        )}
      </Studio>
      <Anno at={L(3.4, CARD.h / 2 - 0.4, CARD.t / 2 + gap)} to={[960, 360]} en="FRONT LAYER" t={labT} align="right" />
      <Anno at={L(3.2, -1.6, 0)} to={[960, 520]} en="PVC CORE" t={labT} align="right" />
      <Ripple at={L(-3.4, STRIPE_Y, -CARD.t / 2 - gap * 1.4)} t={ramp(f, 36, 48) * (1 - ramp(f, 92, 100))} phase={f / 26} color={ORANGE} r={150} />
      <Anno at={L(-3.4, STRIPE_Y, -CARD.t / 2 - gap * 1.4)} to={[110, 1250]} en="MAG STRIPE" hi="मैग्नेटिक पट्टी" t={ramp(f, 36, 52) * (1 - ramp(f, 112, 120))} color={ORANGE} align="left" />
      <Anno at={P(cardPt([0, STRIPE_Y + drop, -CARD.t / 2 - 0.5], cp, q))} to={[110, 1480]} en="= TAPE" hi="टेप जैसी पट्टी" t={ramp(f, 140, 156)} color={ORANGE} align="left" />
    </AbsoluteFill>
  );
};

// ================================================================= 3 · it stores number + expiry (9–11 s)
// grazing extreme macro: magnetic domains on 3 tracks, a read head scanning
export const ShotMacro: React.FC<S> = ({ f }) => {
  const head = interpolate(f, [0, 60], [3.6, -3.4]);
  const cam = { pos: [head + 1.4, STRIPE_Y - 2.4, -4.6] as V3, look: [head - 0.6, STRIPE_Y, -0.05] as V3, fov: 32 };
  return (
    <AbsoluteFill>
      <Studio cam={cam} stops={["#120a06", "#3a1a0c", "#0a1430", "#04060c"]} rim={ORANGE} keyI={1.6}>
        <Card position={[0, 0, 0]} />
        <MagDomains head={head} t={ramp(f, 0, 30)} position={[0, STRIPE_Y, -CARD.t / 2 - 0.03]} rotation={[0, Math.PI, 0]} />
        <mesh position={[head, STRIPE_Y, -CARD.t / 2 - 0.55]}>
          <boxGeometry args={[0.25, 1.5, 0.5]} />
          <meshStandardMaterial color="#3a3d42" metalness={0.9} roughness={0.3} />
        </mesh>
        <pointLight position={[head, STRIPE_Y, -1.5]} intensity={6} distance={4} color={ORANGE} />
      </Studio>
      <Pill text={CARD_NUMBER} tag="TRACK 2" x={540} y={520} t={ramp(f, 10, 18)} />
      <Pill text="08/29" tag="EXP" x={540} y={640} t={ramp(f, 26, 34)} />
      <div style={{ position: "absolute", left: 70, bottom: 260, fontFamily: MONO, fontSize: 26, letterSpacing: 4, color: "rgba(255,255,255,0.7)", opacity: ramp(f, 4, 14) }}>
        N S N N S N S S · TRACK 1 / 2 / 3
      </div>
    </AbsoluteFill>
  );
};

// ================================================================= 4 · same data every single swipe (11–16 s)
// top-down blueprint: each swipe ejects an identical 3D data strip onto a growing stack
const SWIPES = [4, 50, 96];
let domainT: THREE.CanvasTexture | null = null;
const domainTex = () => {
  if (domainT) return domainT;
  const c = document.createElement("canvas");
  c.width = 1024;
  c.height = 128;
  const g = c.getContext("2d")!;
  g.fillStyle = "#120c0a";
  g.fillRect(0, 0, 1024, 128);
  let s = 5;
  for (let row = 0; row < 3; row++)
    for (let x = 8; x < 1016; x += 9) {
      s = (s * 16807) % 2147483647;
      g.fillStyle = s % 2 ? "#ff5a2e" : "#2f7bff";
      g.fillRect(x, 10 + row * 40, 6, 30);
    }
  domainT = new THREE.CanvasTexture(c);
  domainT.colorSpace = THREE.SRGBColorSpace;
  return domainT;
};
export const ShotSame: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [2, 62, 14], look: [2, 0, 1], fov: 32 },
    { f: 150, pos: [2.5, 56, 11], look: [2.5, 0, 0.5], fov: 32 },
  ]);
  let z = 11;
  for (const s of SWIPES) if (f >= s) z = swipeZ(ramp(f, s, s + 28));
  const P = projector(cam);
  return (
    <AbsoluteFill>
      <Plate bg="#0a1730">
        <Env intensity={0.5} />
        <Lights focus={[0, 0, 0]} size={30} keyI={2} rim="#4f8bff" rimI={1.6} dir={[-20, 90, 30]} />
        <CamRig {...cam} />
        <GridFloor size={600} repeat={18} />
        <POS screen="approved" position={[-3, posY, 0]} />
        <Card position={[-3 + railPos(z)[0], railPos(z)[1], z]} quaternion={RAIL_Q} />
        {SWIPES.map((s, i) => {
          const e = ramp(f, s + 22, s + 40);
          if (e <= 0) return null;
          const from: V3 = [-3 + railPos(0)[0], 4, -2];
          const to: V3 = [7.2 + i * 2.1, 0.4 + i * 0.05, 0];
          const k2 = easeOut(e);
          return (
            <mesh key={i} position={[from[0] + (to[0] - from[0]) * k2, from[1] + (to[1] - from[1]) * k2 + Math.sin(k2 * Math.PI) * 3, from[2] + (to[2] - from[2]) * k2]} rotation={[-Math.PI / 2, 0, Math.PI / 2]}>
              <boxGeometry args={[8.5, 1.27, 0.12]} />
              <meshStandardMaterial map={domainTex()} emissiveMap={domainTex()} emissive="#ffffff" emissiveIntensity={0.5} roughness={0.4} />
            </mesh>
          );
        })}
      </Plate>
      {SWIPES.map((s, i) => {
        const [x, y] = P([7.2 + i * 2.1, 0.5, -5.4]);
        return <div key={i} style={{ position: "absolute", left: x - 60, top: y - 70, width: 120, textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 34, color: "#ff9a8f", opacity: ramp(f, s + 36, s + 44) }}>#{i + 1}</div>;
      })}
      {(() => {
        const a = P([6.2, 0.4, -5]), b = P([13.6, 0.4, 5]);
        return <Brackets x={a[0]} y={a[1]} w={b[0] - a[0]} h={b[1] - a[1]} t={ramp(f, 126, 140)} color={ORANGE} />;
      })()}
      <Tag en="IDENTICAL · EVERY TIME" hi="हर बार बिल्कुल एक ही जानकारी" x={540} y={1600} t={ramp(f, 128, 142)} color="#ffb08a" />
      <Pill text={CARD_NUMBER} x={540} y={330} t={ramp(f, 30, 38)} scale={0.85} />
    </AbsoluteFill>
  );
};

// ================================================================= 5 · skimmer hidden in a petrol pump (16–21 s)
// dusk forecourt wide → push in → card goes in → terminal door swings open: skimmer copying the stripe
const HERO: V3 = [-145, 78, -20];
const TERM: V3 = [HERO[0] - 12, HERO[1] + 6, HERO[2]];
const SLOT_W: V3 = [TERM[0] + 7.5, TERM[1] - 4, TERM[2] + 2.1];
export const ShotPump: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [260, 230, 980], look: [-60, 200, 0], fov: 30 },
    { f: 46, pos: [-100, 130, 230], look: [TERM[0], TERM[1] + 4, TERM[2]], fov: 30 },
    { f: 96, pos: [-110, 104, 92], look: [TERM[0] + 2, TERM[1], TERM[2]], fov: 30 },
    { f: 150, pos: [-118, 98, 70], look: [TERM[0] + 4, TERM[1] - 3, TERM[2]], fov: 30 },
  ]);
  const ins = ramp(f, 40, 70);
  const door = ramp(f, 80, 104);
  const P = projector(cam);
  const reader: V3 = [TERM[0] + 7.5, TERM[1] - 4, TERM[2] + 1.6];
  const skim: V3 = [TERM[0] + 7.5, TERM[1] - 6.6, TERM[2] + 2.0];
  return (
    <AbsoluteFill>
      <Plate bg="#0b1736">
        <Env intensity={0.35} />
        <Lights focus={TERM} size={160} keyI={1.2} keyColor="#ffe8cc" rim={ORANGE} rimI={1.2} dir={[60, 200, 160]} />
        <CamRig {...cam} />
        <Forecourt>
          {[-235, -145, 145, 235].map((x, i) => (
            <Pump key={x} position={[x, 78, -20]} screen="insert" door={x === HERO[0] ? door : 0} skimmerGlow={x === HERO[0] ? pulse(f, 100, 108, 140, 150) : 0} amount={i === 2 ? "1500.00" : "0.00"} litres={i === 2 ? "15.84" : "0.00"} cabinet={i % 2 ? "#e4e2dc" : "#d8d6d0"} />
          ))}
        </Forecourt>
        <pointLight position={[TERM[0] + 34, TERM[1] + 40, TERM[2] + 46]} intensity={4200} distance={170} decay={2} color="#ffe2bf" />
        <pointLight position={[TERM[0] - 30, TERM[1] - 10, TERM[2] + 20]} intensity={1400} distance={90} decay={2} color="#6fa8ff" />
        {ins < 1 && <Card position={[SLOT_W[0], SLOT_W[1], SLOT_W[2] + CARD.w / 2 + 14 * (1 - ins) - 3.4 * ins]} quaternion={DIP_Q} />}
        <Stream pts={[reader, [reader[0] - 1, reader[1] - 1.5, reader[2] + 0.8], skim]} flow={f / 30} on={ramp(f, 104, 112)} n={18} size={0.22} />
      </Plate>
      <Ripple at={P(skim)} t={ramp(f, 104, 112)} phase={f / 20} color="#ff5a4a" r={170} />
      <Anno at={P(skim)} to={[110, 1380]} en="SKIMMER" hi="छुपा हुआ स्किमर" t={ramp(f, 104, 118)} color="#ff6a5a" align="left" />
      <Anno at={P(reader)} to={[960, 980]} en="REAL READER" hi="असली रीडर" t={ramp(f, 110, 124)} align="right" />
      <Pill text={CARD_NUMBER} tag="COPIED" x={540} y={460} t={ramp(f, 118, 128)} />
    </AbsoluteFill>
  );
};

// ================================================================= 6 · written onto a blank card (21–26 s)
// dark room lit by a cyan monitor: data streams laptop → writer → blank card → it gets approved
export const ShotClone: React.FC<S> = ({ f }) => {
  if (f < 76) {
    const cam = camAt(f, [
      { f: 0, pos: [16, 14, 40], look: [0, 9, -8], fov: 32 },
      { f: 76, pos: [9, 11, 28], look: [0, 6, -1], fov: 32 },
    ]);
    const run = ramp(f, 30, 54);
    const up = smooth((f - 54) / 20);
    const p: V3 = [-14 + 28 * run, 6 + 3.5 * up, 0 + 5 * up];
    const q = slerp(eulerQuat(0, 0, 0), faceQuat(p, cam.pos), up);
    const scr: V3 = [0, 12, -24];
    const P = projector(cam);
    return (
      <AbsoluteFill>
        <Plate bg="#05080c">
          <Env intensity={0.25} />
          <Lights focus={[0, 0, 0]} size={40} keyI={0.6} rim={CYAN} rimI={1.2} />
          <pointLight position={[0, 14, -14]} intensity={900} distance={70} decay={2} color="#5fd8ff" />
          <pointLight position={[18, 20, 10]} intensity={500} distance={80} decay={2} color={ORANGE} />
          <CamRig {...cam} />
          <Backdrop stops={["#03060a", "#06141c", "#0a2028", "#020406"]} />
          <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[400, 400]} />
            <meshStandardMaterial color="#1b1d20" roughness={0.55} metalness={0.2} />
          </mesh>
          <Laptop position={[0, 0, -16]} />
          <CardWriter position={[0, 0, 0]} />
          <Stream pts={[scr, [-6, 10, -8], [-12, 5, -1]]} flow={f / 26} on={ramp(f, 4, 14) * (1 - ramp(f, 56, 64))} n={30} size={0.22} />
          <Card blank position={p} quaternion={q} />
        </Plate>
        <Anno at={P([2, 15, -24])} to={[960, 300]} en="212 STOLEN CARDS" hi="चोरी का डेटा" t={ramp(f, 6, 20)} color="#ff6a5a" align="right" />
        <Anno at={P([8, 4, 0])} to={[960, 1430]} en="CARD WRITER" hi="कार्ड राइटर" t={ramp(f, 22, 36)} align="right" />
        <Anno at={P(cardPt([1, 0, 0.05], p, q))} to={[110, 1180]} en="BLANK CARD" hi="नकली कार्ड" t={ramp(f, 60, 72)} color={ORANGE} align="left" />
      </AbsoluteFill>
    );
  }
  const g = f - 76;
  const cam = camAt(g, [
    { f: 0, pos: W3([20, posY + 7, 10]), look: W3([3, posY + 2, 0]), fov: 32 },
    { f: 74, pos: [-12, 26, 22], look: [0.5, 2.5, -1], fov: 32 },
  ]);
  const z = swipeZ(ramp(g, 2, 30));
  return (
    <AbsoluteFill>
      <ShopSet cam={cam} screen={g > 34 ? "approved" : "amount"}>
        <Card blank position={W3(railPos(z))} quaternion={qPos(RAIL_Q)} />
      </ShopSet>
      <Bokeh seed={23} color="#ffb070" drift={g / 80} opacity={0.35} />
      <Badge kind="ok" t={ramp(g, 36, 44)} x={540} y={330} size={96} />
      <Tag en="IT WORKS" hi="बिल्कुल आपके कार्ड की तरह" x={540} y={1580} t={ramp(g, 40, 52)} color="#ffb08a" />
    </AbsoluteFill>
  );
};

// ================================================================= 7 · the gold chip is a tiny computer (26–30 s)
// hero exploded view: contact plate, secure chip, antenna coil, core — fully labelled
export const ShotChip: React.FC<S> = ({ f }) => {
  const k = ramp(f, 20, 62);
  const orbit = interpolate(f, [0, 120], [-0.1, -0.75]);
  const r = 34 - 10 * ramp(f, 70, 104) - 14 * easeInOut(ramp(f, 100, 120));
  const look: V3 = [CHIP_L[0] * ramp(f, 70, 115), 0.6 * ramp(f, 70, 115), 1.2 * k];
  const cam = { pos: [Math.sin(orbit) * r + look[0], 7 + 6 * k, Math.cos(orbit) * r] as V3, look, fov: 26 };
  const P = projector(cam);
  const gap = 1.35 * k;
  const q = eulerQuat(0.1, 0, 0);
  const at = (v: V3) => P(cardPt(v, [0, 0, 0], q));
  const away = 1 - ramp(f, 98, 106);
  const lab = ramp(f, 50, 66) * away;
  return (
    <AbsoluteFill>
      <Studio cam={cam} stops={["#020718", "#06205a", "#0d47c9", "#0a1c4c", "#02050f"]} spot="rgba(79,216,234,0.35)" rim={ORANGE}>
        <ExplodedCard rotation={[0.1, 0, 0]} k={k} coilGlow={ramp(f, 56, 76)} dieGlow={ramp(f, 46, 70)} />
      </Studio>
      <Traces from={at([CHIP_L[0], CHIP_L[1], CARD.t / 2 + gap * 1.05])} t={ramp(f, 70, 92) * away} flow={f / 40} n={9} reach={260} />
      <Anno at={at([CHIP_L[0], CHIP_L[1], CARD.t / 2 + gap * 1.9])} to={[110, 360]} en="CONTACT PLATE" t={lab} align="left" color="#ffd27a" />
      <Anno at={at([CHIP_L[0], CHIP_L[1], CARD.t / 2 + gap * 1.05])} to={[110, 520]} en="SECURE CHIP" hi="CPU · CRYPTO · MEMORY" t={ramp(f, 54, 70) * away} align="left" />
      <Anno at={at([CARD.w / 2 - 0.5, 0, CARD.t / 2])} to={[960, 700]} en="ANTENNA" hi="टैप के लिए" t={ramp(f, 58, 74) * away} align="right" color={ORANGE} />
      <Anno at={at([2.4, -1.8, -CARD.t / 2 - gap])} to={[960, 1320]} en="PVC LAYERS" t={ramp(f, 62, 78) * away} align="right" />
    </AbsoluteFill>
  );
};

// ================================================================= 8 · a new code for every payment — copies are useless (30–39 s)
// chip macro → the payment network as a 3D map: code travels to the bank, approval returns; a copied code is rejected
const N_POS: V3 = [-34, 0, 46], N_ACQ: V3 = [26, 0, 24], N_HUB: V3 = [-22, 0, -26], N_ISS: V3 = [24, 0, -72], N_BAD: V3 = [-44, 0, -84];
const arc = (a: V3, b: V3, h = 14): V3[] => [
  [a[0], 6, a[2]],
  [a[0] + (b[0] - a[0]) * 0.33, h, a[2] + (b[2] - a[2]) * 0.33],
  [a[0] + (b[0] - a[0]) * 0.66, h, a[2] + (b[2] - a[2]) * 0.66],
  [b[0], 6, b[2]],
];
const ROUTE: V3[] = [...arc(N_POS, N_ACQ), ...arc(N_ACQ, N_HUB).slice(1), ...arc(N_HUB, N_ISS).slice(1)];
const BACK: V3[] = [...ROUTE].reverse().map((p) => [p[0] + 2.5, p[1] + 1, p[2] + 2.5] as V3);
const BAD: V3[] = arc(N_BAD, N_ISS, 18);
export const ShotCode: React.FC<S> = ({ f }) => {
  if (f < 58) {
    const cam = camAt(f, [
      { f: 0, pos: W3([-9, posY + 6, 20]), look: W3([0, posY, 9]), fov: 30 },
      { f: 58, pos: W3([-7, posY + 4.5, 15]), look: W3([0, posY - 0.2, 8]), fov: 30 },
    ]);
    const inside = 3.4 * ramp(f, 4, 30) - 12 * (1 - ramp(f, 4, 30));
    const p = W3(dipPos(inside));
    const q = qPos(DIP_Q);
    const P = projector(cam);
    return (
      <AbsoluteFill>
        <ShopSet cam={cam} screen={f < 36 ? "amount" : "processing"} ghost={ramp(f, 20, 34)} pinsGlow={ramp(f, 30, 40)}>
          <Card position={p} quaternion={q} chipGlow={ramp(f, 30, 40)} />
        </ShopSet>
        <Pill text="7F2A 9C41" tag="NEW CODE" color={CYAN} x={540} y={480} t={ramp(f, 38, 48)} />
        <Ripple at={P(cardPt(CHIP_L, p, q))} t={ramp(f, 30, 38)} phase={f / 16} r={160} />
        <Traces from={P(cardPt(CHIP_L, p, q))} t={ramp(f, 34, 52)} flow={f / 30} n={6} reach={200} seed={7} />
        <Anno at={P(cardPt(CHIP_L, p, q))} to={[110, 1300]} en="CHIP ↔ READER" hi="चिप और मशीन की बातचीत" t={ramp(f, 30, 44)} align="left" />
      </AbsoluteFill>
    );
  }
  const g = f - 58;
  const u = ramp(g, 8, 70);
  const back = ramp(g, 92, 132);
  const bad = ramp(g, 150, 186);
  const pk = packetAt(ROUTE, u);
  const cam = camAt(g, [
    { f: 0, pos: [-14, 175, 215], look: [-16, 0, 14], fov: 34 },
    { f: 76, pos: [6, 230, 130], look: [0, 0, -26], fov: 34 },
    { f: 140, pos: [-8, 320, 120], look: [-8, 0, -18], fov: 34 },
    { f: 212, pos: [N_ISS[0] - 40, 150, N_ISS[2] + 150], look: [N_ISS[0] - 16, 4, N_ISS[2] - 6], fov: 34 },
  ]);
  const P = projector(cam);
  const lbl = (p: V3, en: string, hi: string, t: number, side: "left" | "right", dy = -120, color?: string) => {
    const a = P([p[0], 22, p[2]]);
    return <Anno at={a} to={[side === "right" ? Math.min(980, a[0] + 140) : Math.max(100, a[0] - 140), a[1] + dy]} en={en} hi={hi} t={t} align={side} color={color} />;
  };
  const checks = ramp(g, 70, 84);
  const pkS = P(pk);
  const badS = P(packetAt(BAD, bad));
  return (
    <AbsoluteFill>
      <Plate bg="#06112a">
        <Env intensity={0.5} />
        <Lights focus={[0, 0, -10]} size={120} keyI={1.8} rim="#4f8bff" rimI={2} dir={[-60, 140, 80]} />
        <CamRig {...cam} />
        <Backdrop stops={["#020611", "#071a44", "#0b2a6b", "#06112a"]} radius={1500} />
        <GridFloor size={1200} repeat={24} />
        <POS screen={back > 0.98 ? "approved" : "processing"} position={[N_POS[0], posY * 3, N_POS[2]]} rotation={[0, 0.4, 0]} scale={3} />
        <BankBuilding position={N_ACQ} glow={pulse(g, 26, 34, 40, 50)} />
        <Hub position={N_HUB} spin={g / 30} glow={pulse(g, 40, 48, 54, 62)} />
        <BankBuilding position={N_ISS} glow={checks} color="#e6ecf6" />
        <group position={N_BAD}>
          <Laptop scale={0.9} />
        </group>
        <DataPath pts={ROUTE} draw={ramp(g, 0, 70)} radius={0.35} />
        <DataPath pts={BACK} draw={back * 1.02} color={OK_GREEN} radius={0.3} />
        <DataPath pts={BAD} draw={bad} color="#ff5a4a" radius={0.3} opacity={0.8} />
        <Packet pts={ROUTE} u={u < 1 ? u : 0} color={CYAN} size={1.6} />
        <Packet pts={BACK} u={back < 1 ? back : 0} color={OK_GREEN} size={1.6} />
        {bad < 0.92 && <Packet pts={BAD} u={bad} color="#9aa0a6" size={1.6} />}
        {bad >= 0.92 && (
          <mesh position={[N_ISS[0] - 14, 14, N_ISS[2] - 4]} rotation={[0, 0.6, 0]}>
            <boxGeometry args={[0.6, 16, 18]} />
            <meshBasicMaterial color="#ff4a3d" toneMapped={false} transparent opacity={0.55 * (1 - ramp(g, 200, 212))} />
          </mesh>
        )}
      </Plate>
      <Ripple at={P([N_ISS[0], 22, N_ISS[2]])} t={ramp(g, 68, 76) * (1 - ramp(g, 130, 140))} phase={g / 22} color={OK_GREEN} r={150} />
      {lbl(N_POS, "SHOP POS", "दुकान की मशीन", ramp(g, 2, 14) * (1 - ramp(g, 60, 70)), "right")}
      {lbl(N_ACQ, "SHOP'S BANK", "दुकान का बैंक", ramp(g, 22, 34) * (1 - ramp(g, 70, 78)), "right")}
      {lbl(N_HUB, "PAYMENT NETWORK", "पेमेंट नेटवर्क", ramp(g, 38, 50) * (1 - ramp(g, 84, 92)), "left")}
      {lbl(N_ISS, "YOUR BANK", "आपका बैंक", ramp(g, 56, 68) * (1 - ramp(g, 140, 148)), "right", -160)}
      {u > 0.01 && u < 0.99 && <Pill text="7F2A 9C41" color={CYAN} x={pkS[0]} y={pkS[1] - 70} t={1} scale={0.7} />}
      <div style={{ position: "absolute", left: 120, top: 300, opacity: checks * (1 - ramp(g, 136, 146)), fontFamily: MONO, fontSize: 34, lineHeight: 1.7, color: "#d9fbff" }}>
        {["CARD VALID", "BALANCE OK", "CODE: FIRST USE"].map((s, i) => (
          <div key={s} style={{ opacity: ramp(g, 72 + i * 7, 80 + i * 7), display: "flex", alignItems: "center", gap: 16 }}>
            <Badge kind="ok" t={ramp(g, 72 + i * 7, 80 + i * 7)} size={40} />
            {s}
          </div>
        ))}
      </div>
      <Badge kind="ok" t={ramp(g, 130, 138) * (1 - ramp(g, 146, 152))} x={540} y={520} size={110} />
      {bad > 0.01 && bad < 0.92 && <Pill text="7F2A 9C41" tag="COPY" color="#9aa0a6" x={badS[0]} y={badS[1] - 70} t={1} scale={0.7} />}
      <Pill text="7F2A 9C41" tag="ALREADY USED" color="#ff5a4a" x={540} y={420} t={ramp(g, 186, 194)} strike={ramp(g, 194, 204)} badge="no" badgeT={ramp(g, 190, 198)} />
      <Tag en="COPY = USELESS" hi="कॉपी किया कोड — बेकार" x={540} y={1600} t={ramp(g, 192, 204)} color="#ff9a8f" />
    </AbsoluteFill>
  );
};

// ================================================================= 9 · most cards in India are chip cards now (39–44 s)
// full-screen editorial page: cream paper, marker highlights, hand-drawn circle
export const ShotShift: React.FC<S> = ({ f }) => {
  const cam = { pos: [0, 0, 60] as V3, look: [0, -0.5, 0] as V3, fov: 26 };
  const P = projector(cam);
  const topRot = Math.PI + 0.28 - 0.1 * smooth(f / 150);
  const botRot = -0.28 + 0.1 * smooth(f / 150);
  const a = smooth(f / 20), b = smooth((f - 8) / 20);
  const botP: V3 = [0, -6 - 4 * (1 - b), 0];
  const chip = P(cardPt(CHIP_L, botP, eulerQuat(0.04, botRot, 0)));
  const hl = ramp(f, 20, 40);
  const circ = ramp(f, 54, 78);
  return (
    <AbsoluteFill style={{ background: "#efe7d6" }}>
      <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(120,100,70,0.04) 0 2px, transparent 2px 5px), radial-gradient(ellipse at 50% 40%, transparent 50%, rgba(120,90,50,0.18) 100%)" }} />
      <div style={{ position: "absolute", left: 70, top: 210, right: 70 }}>
        <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 80, lineHeight: 1.15, color: "#161412", marginTop: 10, opacity: ramp(f, 4, 16) }}>
          आज ज़्यादातर कार्ड{" "}
          <span style={{ position: "relative", whiteSpace: "nowrap" }}>
            <span style={{ position: "absolute", left: -8, right: -8, bottom: 8, height: 36, background: "#ffb347", transform: `scaleX(${hl})`, transformOrigin: "left" }} />
            <span style={{ position: "relative" }}>चिप वाले</span>
          </span>
        </div>
      </div>
      <Plate bg="transparent" post={false}>
        <ambientLight intensity={0.4} />
        <Env intensity={0.5} />
        <directionalLight position={[-20, 30, 40]} intensity={2.4} castShadow shadow-mapSize={[1024, 1024]} />
        <CamRig {...cam} />
        <mesh position={[0, 0, -2]} receiveShadow>
          <planeGeometry args={[200, 200]} />
          <shadowMaterial opacity={0.22} />
        </mesh>
        <Card position={[0, 4.2 + 4 * (1 - a), 0]} rotation={[0.04, topRot, 0]} />
        <Card position={botP} rotation={[0.04, botRot, 0]} />
      </Plate>
      <div style={{ position: "absolute", left: 70, top: 880, fontFamily: IN, fontWeight: 800, fontSize: 52, color: "#161412", opacity: ramp(f, 24, 34) }}>
        <span style={{ position: "relative" }}>
          SWIPE
          <span style={{ position: "absolute", left: -6, right: -6, top: "52%", height: 7, background: "#d7372b", transform: `scaleX(${ramp(f, 34, 44)}) rotate(-3deg)`, transformOrigin: "left" }} />
        </span>
        <span style={{ fontFamily: HI, fontWeight: 600, fontSize: 36, color: "#5c534a", marginLeft: 20 }}>हर बार वही डेटा</span>
      </div>
      <div style={{ position: "absolute", left: 70, top: 1590, fontFamily: IN, fontWeight: 800, fontSize: 52, color: "#161412", opacity: ramp(f, 40, 50) }}>
        DIP / TAP
        <span style={{ fontFamily: HI, fontWeight: 600, fontSize: 36, color: "#2f7a55", marginLeft: 20 }}>हर बार नया कोड ✓</span>
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <path d={`M ${chip[0] + 95} ${chip[1] - 10} C ${chip[0] + 95} ${chip[1] - 90}, ${chip[0] - 100} ${chip[1] - 95}, ${chip[0] - 100} ${chip[1] - 5} C ${chip[0] - 100} ${chip[1] + 80}, ${chip[0] + 90} ${chip[1] + 85}, ${chip[0] + 105} ${chip[1] - 20}`} fill="none" stroke="#2f7a55" strokeWidth={7} strokeLinecap="round" strokeDasharray={900} strokeDashoffset={900 * (1 - circ)} />
        <path d={`M ${chip[0] + 120} ${chip[1] - 60} q 120 -80 220 -40`} fill="none" stroke="#2f7a55" strokeWidth={5} strokeDasharray={300} strokeDashoffset={300 * (1 - ramp(f, 76, 90))} />
      </svg>
      <div style={{ position: "absolute", left: chip[0] + 350, top: chip[1] - 140, fontFamily: HI, fontWeight: 700, fontSize: 36, color: "#2f7a55", opacity: ramp(f, 86, 96), transform: "rotate(-4deg)" }}>छोटा कंप्यूटर</div>
    </AbsoluteFill>
  );
};

// ================================================================= 10 · the stripe is on its way out (44–49 s)
// stripe physically peels away and breaks into flakes; timeline ruler runs to 2033
export const ShotNoStripe: React.FC<S> = ({ f }) => {
  const orbit = interpolate(f, [0, 150], [0.35, -0.2]);
  const cam = { pos: [Math.sin(orbit) * 44, 4, Math.cos(orbit) * 44] as V3, look: [0, 1.2, 0] as V3, fov: 24 };
  const peel = ramp(f, 16, 82);
  const dis = ramp(f, 80, 116);
  const year = Math.round(interpolate(f, [30, 110], [2024, 2033], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <AbsoluteFill>
      <Studio cam={cam} stops={["#060a1c", "#1a2350", "#7a3a2c", "#e3793a", "#1c120c"]} rim="#6fb6ff">
        <group position={[0, 2, 0]} rotation={[0.05, Math.PI, 0]}>
          <Card stripe={0} />
          {(() => {
            const line = Math.max(-CARD.w / 2, CARD.w / 2 - peel * (CARD.w + 1.5));
            const wd = CARD.w / 2 - line;
            return wd > 0.01 ? (
              <mesh position={[-(line + wd / 2), STRIPE_Y, -CARD.t / 2 - 0.011]} rotation={[0, Math.PI, 0]}>
                <planeGeometry args={[wd, 1.29]} />
                <meshStandardMaterial color="#17305c" roughness={0.45} metalness={0.1} />
              </mesh>
            ) : null;
          })()}
          <PeelStripe peel={peel} dissolve={dis} position={[0, STRIPE_Y, -CARD.t / 2 - 0.012]} rotation={[0, Math.PI, 0]} />
        </group>
      </Studio>
      <div style={{ position: "absolute", left: 90, right: 90, top: 1440, opacity: ramp(f, 20, 32) }}>
        <div style={{ height: 3, background: "rgba(255,255,255,0.6)" }} />
        {Array.from({ length: 10 }).map((_, i) => (
          <div key={i} style={{ position: "absolute", left: `${(i / 9) * 100}%`, top: -10, width: 2, height: i % 3 === 0 ? 26 : 16, background: "rgba(255,255,255,0.7)" }} />
        ))}
        <div style={{ position: "absolute", left: `${((year - 2024) / 9) * 100}%`, top: -22, width: 18, height: 18, marginLeft: -9, borderRadius: 9, background: ORANGE, boxShadow: `0 0 18px ${ORANGE}` }} />
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 26, fontFamily: MONO, fontSize: 28, color: "rgba(255,255,255,0.75)" }}>
          <span>2024</span>
          <span>2027</span>
          <span>2030</span>
          <span style={{ color: "#fff", fontWeight: 700 }}>2033</span>
        </div>
      </div>
      <div style={{ position: "absolute", width: 1080, top: 300, textAlign: "center", opacity: ramp(f, 30, 42) }}>
        <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 120, color: "#fff", letterSpacing: 6 }}>{year}</div>
        <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 40, color: "#ffd0b0", marginTop: 4 }}>पट्टी हटाने की तैयारी</div>
      </div>
      <Pill text="2033" tag="NO STRIPE BY" color={CYAN} x={540} y={1620} t={ramp(f, 104, 114)} />
    </AbsoluteFill>
  );
};

// ================================================================= 11 · but when you swipe, the chip isn't used at all (49–54 s)
// x-ray card: stripe lights up, chip goes dark; then the swipe from above with the reading streamed off the stripe
export const ShotUnused: React.FC<S> = ({ f }) => {
  if (f < 52) {
    const cam = camAt(f, [
      { f: 0, pos: [-16, 6, 40], look: [0, 0.5, 0], fov: 24 },
      { f: 52, pos: [-10, 4, 34], look: [0, 0.6, 0], fov: 24 },
    ]);
    const P = projector(cam);
    const q = eulerQuat(0, 0.35, 0);
    return (
      <AbsoluteFill>
        <Studio cam={cam} stops={["#03050c", "#0c1a3a", "#14284d", "#04060c"]} rim={ORANGE}>
          <ExplodedCard rotation={[0, 0.35, 0]} xray={ramp(f, 4, 20)} stripeHot={ramp(f, 16, 28)} chipOff={ramp(f, 24, 36)} />
        </Studio>
        <Anno at={P(cardPt([1.5, STRIPE_Y, -CARD.t / 2], [0, 0, 0], q))} to={[960, 520]} en="STRIPE: ON" hi="पट्टी पढ़ी गई" t={ramp(f, 18, 30)} color={ORANGE} align="right" />
        <Anno at={P(cardPt(CHIP_L, [0, 0, 0], q))} to={[110, 1300]} en="CHIP: OFF" hi="चिप बंद" t={ramp(f, 28, 40)} color="#9aa0a6" align="left" />
      </AbsoluteFill>
    );
  }
  const g = f - 52;
  const cam = camAt(g, [
    { f: 0, pos: [10, 46, 14], look: [3, 0, 0], fov: 30 },
    { f: 98, pos: [8, 40, 10], look: [3, 0, -1], fov: 30 },
  ]);
  const z = swipeZ(ramp(g, 6, 44));
  const cardP: V3 = [-3 + railPos(z)[0], railPos(z)[1], z];
  const head: V3 = [-3 + POS_DIM.w / 2 + 0.6, 3.8, -1];
  return (
    <AbsoluteFill>
      <Plate bg="#0a1730">
        <Env intensity={0.5} />
        <Lights focus={[0, 0, 0]} size={30} keyI={2} rim={ORANGE} rimI={1.6} dir={[-20, 90, 30]} />
        <CamRig {...cam} />
        <GridFloor size={600} repeat={18} />
        <POS screen={g > 46 ? "approved" : "processing"} position={[-3, posY, 0]} />
        <ExplodedCard position={cardP} quaternion={RAIL_Q} xray={0.85} stripeHot={1} chipOff={1} />
        <Stream pts={[head, [-1, 5, -1], [-3, posY + 1.5, -4.6]]} flow={g / 24} on={pulse(g, 10, 16, 40, 48)} n={20} size={0.25} />
      </Plate>
      <Tag en="CHIP NOT USED" hi="चिप का इस्तेमाल ही नहीं" x={540} y={1580} t={ramp(g, 40, 52)} color="#ff9a8f" />
      <Badge kind="no" t={ramp(g, 50, 60)} x={540} y={360} size={100} />
    </AbsoluteFill>
  );
};

// ================================================================= 12 · next time a machine asks you to swipe — dip or tap instead (54–59 s)
// screen asks to swipe → the card turns away from the rail → POS cutaway: pins meet the chip pads → approved
export const ShotDip: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: W3([-8, posY + 44, 12]), look: W3([2, posY, 0]), fov: 30 },
    { f: 56, pos: W3([-10, posY + 34, 20]), look: W3([0, posY, 3]), fov: 30 },
    { f: 96, pos: W3([-10, posY + 5, 17]), look: W3([0, posY - 0.3, 7.5]), fov: 30 },
    { f: 150, pos: W3([-12, posY + 9, 20]), look: W3([0, posY, 6]), fov: 30 },
  ]);
  const hesit = pulse(f, 10, 28, 36, 52);
  const dipIn = ramp(f, 60, 94);
  const screen: PosState = f < 94 ? "swipe" : f < 104 ? "processing" : "approved";
  const p = f < 56 ? W3([railPos(10)[0] + 4 - 3 * hesit, railPos(10)[1] + 3, 12 - 3 * hesit]) : W3(dipPos(3.4 * dipIn - 10 * (1 - dipIn)));
  const q = f < 56 ? qPos(RAIL_Q) : qPos(DIP_Q);
  const P = projector(cam);
  return (
    <AbsoluteFill>
      <ShopSet cam={cam} screen={screen} ghost={ramp(f, 70, 86) * (1 - ramp(f, 118, 132))} pinsGlow={ramp(f, 92, 100)}>
        <Card position={p} quaternion={q} chipGlow={ramp(f, 92, 102) * (1 - ramp(f, 124, 134))} />
      </ShopSet>
      <Bokeh seed={31} color="#ffb070" drift={f / 120} opacity={0.3} />
      {f < 60 && <Badge kind="no" t={ramp(f, 30, 38) * (1 - ramp(f, 50, 56))} x={760} y={760} size={90} />}
      {f > 80 && f < 120 && <Anno at={P(cardPt(CHIP_L, p, q))} to={[110, 1280]} en="CONTACT PINS" hi="पिन चिप को छूते हैं" t={ramp(f, 84, 96) * (1 - ramp(f, 112, 120))} align="left" />}
      <Ripple at={P(cardPt(CHIP_L, p, q))} t={ramp(f, 94, 102) * (1 - ramp(f, 126, 134))} phase={f / 18} color={OK_GREEN} r={140} />
      <Badge kind="ok" t={ramp(f, 106, 114)} x={540} y={330} size={110} />
      <Tag en="DIP  ·  TAP" hi="कार्ड डालें या टैप करें" x={540} y={1580} t={ramp(f, 108, 120)} />
    </AbsoluteFill>
  );
};

// ================================================================= 13 · chip "not working" at the pump? use another one (59–63.5 s)
// error screen close-up → lateral tracking shot across the forecourt to the other island → approved
const OTHER: V3 = [145, 78, -20];
export const ShotPumpErr: React.FC<S> = ({ f }) => {
  const t1: V3 = [HERO[0] - 12, HERO[1] + 18, HERO[2]];
  const t2: V3 = [OTHER[0] - 12, OTHER[1] + 10, OTHER[2]];
  const cam = camAt(f, [
    { f: 0, pos: [t1[0] + 4, t1[1] + 4, 52], look: t1, fov: 30 },
    { f: 40, pos: [t1[0] + 8, t1[1] + 6, 62], look: t1, fov: 30 },
    { f: 56, pos: [t1[0] + 8, t1[1] + 4, 92], look: t1, fov: 30 },
    { f: 76, pos: [t2[0] - 8, t2[1] + 8, 112], look: t2, fov: 30 },
    { f: 90, pos: [t2[0] - 2, t2[1] + 6, 84], look: t2, fov: 30 },
    { f: 135, pos: [t2[0] + 6, t2[1] + 4, 66], look: t2, fov: 30 },
  ]);
  const ins = ramp(f, 92, 112);
  const slot: V3 = [OTHER[0] - 12 + 7.5, OTHER[1] + 6 - 4, OTHER[2] + 2.1];
  return (
    <AbsoluteFill>
      <Plate bg="#0b1736">
        <Env intensity={0.35} />
        <Lights focus={[0, 80, 0]} size={300} keyI={1.2} keyColor="#ffe8cc" rim={ORANGE} rimI={1.2} dir={[60, 200, 160]} />
        <CamRig {...cam} />
        <Forecourt>
          <Pump position={HERO} screen="error" />
          <Pump position={[-235, 78, -20]} screen="insert" cabinet="#e4e2dc" />
          <Pump position={OTHER} screen={ins > 0.95 ? "approved" : "insert"} />
          <Pump position={[235, 78, -20]} screen="insert" cabinet="#e4e2dc" />
        </Forecourt>
        <pointLight position={[t1[0] + 34, t1[1] + 36, 50]} intensity={3400} distance={170} decay={2} color="#ffe2bf" />
        <pointLight position={[t2[0] + 34, t2[1] + 36, 50]} intensity={3400} distance={170} decay={2} color="#ffe2bf" />
        {f > 84 && ins < 1 && <Card position={[slot[0], slot[1], slot[2] + CARD.w / 2 + 14 * (1 - ins) - 3.4 * ins]} quaternion={DIP_Q} />}
      </Plate>
      <Badge kind="no" t={ramp(f, 10, 20) * (1 - ramp(f, 44, 52))} x={860} y={520} size={100} />
      <Tag en="CHIP ERROR? SWIPE?" hi="नहीं — दूसरी मशीन" x={540} y={1380} t={ramp(f, 16, 28) * (1 - ramp(f, 46, 54))} color="#ff9a8f" />
      <Tag en="USE ANOTHER MACHINE" hi="दूसरी मशीन इस्तेमाल करें" x={540} y={1730} t={ramp(f, 100, 112)} />
    </AbsoluteFill>
  );
};

// ================================================================= 14 · outro
export const ShotOutro: React.FC<S> = ({ f }) => {
  const cam = { pos: [0, 0.4, 44] as V3, look: [0, 0, 0] as V3, fov: 22 };
  const logo = ramp(f, 18, 36);
  const sweep = interpolate(f, [0, 30], [-14, 14], { extrapolateRight: "clamp" });
  const streak = interpolate(f, [14, 38], [-0.4, 1.4], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ filter: `brightness(${1 - 0.72 * logo}) blur(${logo * 7}px)` }}>
        <Studio cam={cam} stops={["#02040c", "#0a1838", "#14284d", "#03050c"]} rim={ORANGE}>
          <Card position={[0, 0, 0]} rotation={[0.08, -0.5 + f * 0.012, 0]} />
          <pointLight position={[sweep, 6, 10]} intensity={300} distance={40} decay={2} color="#ffffff" />
        </Studio>
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 905, left: `${streak * 100 - 30}%`, width: "60%", height: 5, background: "linear-gradient(90deg, transparent, #C0010F, #ff6a5a, #C0010F, transparent)", opacity: 1 - ramp(f, 40, 52) }} />
      <div style={{ position: "absolute", top: 640, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", opacity: logo, transform: `scale(${1.06 - 0.06 * logo})` }}>
        <Img src={staticFile("debit/logo/justknowit-white.png")} style={{ width: 620 }} />
        <div style={{ width: 240 * logo, height: 6, background: "#C0010F", margin: "34px 0 26px" }} />
        <div style={{ fontFamily: IN, fontSize: 44, color: "rgba(255,255,255,0.9)", opacity: ramp(f, 30, 42) }}>Curiosity starts here.</div>
        <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 36, color: "rgba(255,255,255,0.75)", marginTop: 14, opacity: ramp(f, 36, 48) }}>ऐसी और जानकारी के लिए फॉलो करें</div>
      </div>
    </AbsoluteFill>
  );
};

export const SHOT_COMPONENTS: Record<string, React.FC<S>> = {
  swipe: ShotSwipe,
  stripe: ShotStripe,
  macro: ShotMacro,
  same: ShotSame,
  pump: ShotPump,
  clone: ShotClone,
  chip: ShotChip,
  code: ShotCode,
  shift: ShotShift,
  nostripe: ShotNoStripe,
  unused: ShotUnused,
  dip: ShotDip,
  pumpErr: ShotPumpErr,
  outro: ShotOutro,
};
