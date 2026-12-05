// The 14 shots. Each receives its local frame `f` (0 = first frame of the shot).
import React from "react";
import * as THREE from "three";
import { AbsoluteFill, Img, interpolate, staticFile } from "remotion";
import { CamRig, Counter, DarkStudio, Env, Lights, Plate, eulerQuat, faceQuat, mix3, slerp } from "./stage";
import { CHIP_POS, Card, Cassette, CardWriter, ChipModule, Laptop, POS, POS_DIM, Pump, STRIPE_Y } from "./models";
import { Badge, Callout, DataBars, Pill, Tag } from "./overlays";
import { CARD, CARD_NUMBER, CYAN, PosState, PumpScreen, RED_GLOW } from "./tex";
import { V3, camAt, easeInOut, pulse, ramp, smooth } from "./timeline";
import { HI, IN } from "./fonts";

type S = { f: number };

// ---------------------------------------------------------------- POS geometry helpers
const POS_ROT = -0.55; // POS lies diagonally on the counter, customer end towards bottom-left
const posY = POS_DIM.h / 2;
const yAxis = new THREE.Vector3(0, 1, 0);
/** POS-local point → world */
const W3 = (p: V3, rot = POS_ROT): V3 => {
  const v = new THREE.Vector3(...p).applyAxisAngle(yAxis, rot);
  return [v.x, v.y, v.z];
};
const qPos = (q: THREE.Quaternion, rot = POS_ROT) => new THREE.Quaternion().setFromAxisAngle(yAxis, rot).multiply(q);
/** card standing in the side rail, front facing outward */
const RAIL_Q = eulerQuat(0, Math.PI / 2, 0);
const railPos = (z: number): V3 => [POS_DIM.w / 2 + 0.45, posY + 2.35 + CARD.h / 2 - 0.9, z];
/** card flat, chip up, chip-end pointing into the front slot */
const DIP_Q = new THREE.Quaternion().setFromAxisAngle(yAxis, -Math.PI / 2).multiply(eulerQuat(-Math.PI / 2, 0, 0));
const dipPos = (inside: number): V3 => [0, posY - 0.25, POS_DIM.l / 2 + CARD.w / 2 - inside];
const TAP_Q = eulerQuat(-Math.PI / 2 + 0.25, 0, 0.15);

const PosScene: React.FC<{ screen: PosState; amount?: string; children?: React.ReactNode; cam: { pos: V3; look: V3; fov?: number }; shop?: number }> = ({ screen, amount, children, cam, shop = 1 }) => (
  <Plate bg="#3a2d22">
    <Env intensity={0.6} />
    <Lights focus={[0, 0, 0]} size={28} />
    <CamRig {...cam} />
    <Counter shop={shop} />
    <POS screen={screen} amount={amount} position={[0, posY, 0]} rotation={[0, POS_ROT, 0]} />
    {children}
  </Plate>
);

const DarkScene: React.FC<{ children: React.ReactNode; cam: { pos: V3; look: V3; fov?: number }; exposure?: number }> = ({ children, cam, exposure = 1 }) => (
  <Plate bg="#2b2e33">
    <Env intensity={0.7} exposure={exposure} />
    <Lights focus={[0, 0, 0]} size={20} key={2.2} />
    <CamRig {...cam} />
    <DarkStudio />
    {children}
  </Plate>
);

/** world-space card from a POS-local pose */
const PosCard: React.FC<{ p: V3; q: THREE.Quaternion; blank?: boolean; cardGlow?: number; chipGlow?: number }> = ({ p, q, ...rest }) => (
  <Card position={W3(p)} quaternion={qPos(q)} {...rest} />
);

/** point 38 cm from the camera towards `to` (card fills ~70% of the width) */
const floatAt = (c: V3, to: V3): V3 => {
  const d = new THREE.Vector3(...to).sub(new THREE.Vector3(...c)).normalize().multiplyScalar(38);
  return [c[0] + d.x, c[1] + d.y, c[2] + d.z];
};
/** swipe progress → rail z (card fully passes the read head) */
const swipeZ = (t: number) => 11 - 23 * easeInOut(t);

// ================================================================= 1 · swipe (0–3 s)
export const ShotSwipe: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [-9, 31, 27], look: [0.5, 1, 0], fov: 32 },
    { f: 40, pos: [-8, 30, 25], look: [0.8, 1.5, 0], fov: 32 },
    { f: 90, pos: [-13, 40, 36], look: [1, 4, 2], fov: 32 },
  ]);
  const swipe = ramp(f, 2, 40);
  const lift = smooth((f - 40) / 22);
  // floating target: in front of the camera, upper half of frame
  const float = floatAt(cam.pos, [1, 4, 2]);
  const from = W3(railPos(swipeZ(1)));
  const p = mix3(from, float, lift);
  const q = slerp(qPos(RAIL_Q), faceQuat(float, cam.pos), lift);
  return (
    <AbsoluteFill>
      <PosScene screen="amount" cam={cam}>
        <Card position={lift > 0 ? p : W3(railPos(swipeZ(swipe)))} quaternion={lift > 0 ? q : qPos(RAIL_Q)} cardGlow={ramp(f, 58, 70)} />
      </PosScene>
      <Callout text="DEBIT CARD" hi="डेबिट कार्ड" x={140} y={330} toX={300} toY={560} t={ramp(f, 64, 78)} />
    </AbsoluteFill>
  );
};

// ================================================================= 2 · stripe (3–9 s)
export const ShotStripe: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [0, 2, 54], look: [0, 0.6, 0], fov: 22 },
    { f: 110, pos: [0, 1.2, 46], look: [0, 0.8, 0], fov: 22 },
    { f: 180, pos: [0, 3.0, 58], look: [0, 1.8, 0], fov: 22 },
  ]);
  const enter = smooth(f / 22);
  const cass = smooth((f - 112) / 26);
  const cardY = -6 * (1 - enter) - 3.2 * cass;
  return (
    <DarkScene cam={cam}>
      <Card position={[0, cardY, 0]} rotation={[0.06, Math.PI + 0.12 * Math.sin(f / 60), 0]} stripeGlow={ramp(f, 26, 40)} />
      {cass > 0.001 && (
        <group position={[0, 5.4 + 8 * (1 - cass), -0.5]} rotation={[0.05, 0.1 * Math.sin(f / 50), 0]}>
          <Cassette />
        </group>
      )}
    </DarkScene>
  );
};

// ================================================================= 3 · macro on the stripe (9–11 s)
export const ShotMacro: React.FC<S> = ({ f }) => {
  const x = interpolate(f, [0, 60], [2.6, -2.2]);
  const cam = { pos: [x, STRIPE_Y - 0.15, 13] as V3, look: [x, STRIPE_Y - 0.15, 0] as V3, fov: 30 };
  return (
    <AbsoluteFill>
      <DarkScene cam={cam}>
        <Card position={[0, 0, 0]} rotation={[0, Math.PI, 0]} />
      </DarkScene>
      <DataBars y={960 - 45} h={320} t={ramp(f, 2, 8)} scan={ramp(f, 3, 40)} />
      <Pill text={CARD_NUMBER} x={540} y={560} t={ramp(f, 12, 20)} />
      <Pill text="08/29" tag="EXP" x={540} y={680} t={ramp(f, 30, 38)} />
    </AbsoluteFill>
  );
};

// ================================================================= 4 · same data every swipe (11–16 s)
const SWIPES = [6, 52, 98];
export const ShotSame: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [-24, 13, 30], look: [2, 4, -4], fov: 34 },
    { f: 150, pos: [-20, 13, 26], look: [2, 4.5, -4], fov: 34 },
  ]);
  let z = 11;
  for (const s of SWIPES) if (f >= s) z = swipeZ(ramp(f, s, s + 30));
  return (
    <AbsoluteFill>
      <PosScene screen="approved" cam={cam}>
        <PosCard p={railPos(z)} q={RAIL_Q} />
      </PosScene>
      {SWIPES.map((s, i) => (
        <Pill key={i} text={CARD_NUMBER} x={540} y={250 + i * 112} t={ramp(f, s + 24, s + 32)} />
      ))}
    </AbsoluteFill>
  );
};

// ================================================================= 5 · skimmer in a petrol pump (16–21 s)
const SLOT: V3 = [-4.5, 2, 2.1];
const PUMP_DIP_Q = DIP_Q;
export const ShotPump: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [18, 34, 78], look: [16, 30, 0], fov: 26 },
    { f: 42, pos: [-2, 12, 108], look: [-8, 6, 0], fov: 26 },
    { f: 150, pos: [-3, 10, 96], look: [-7, 5, 0], fov: 26 },
  ]);
  const ins = ramp(f, 66, 96);
  const card: V3 = [SLOT[0], SLOT[1], SLOT[2] + CARD.w / 2 + 9 * (1 - ins) - 3.2 * ins];
  const xray = ramp(f, 40, 56);
  const screen: PumpScreen = f > 96 ? "reading" : "insert";
  return (
    <AbsoluteFill>
      <Plate bg="#cfccc5">
        <Env intensity={0.65} />
        <Lights focus={[0, 0, 0]} size={60} />
        <CamRig {...cam} />
        <mesh position={[0, 0, -40]}>
          <planeGeometry args={[600, 400]} />
          <meshStandardMaterial color="#cbc8c1" roughness={0.9} />
        </mesh>
        <Pump screen={screen} amount="0.00" litres="0.00" xray={xray} skimmerGlow={xray * (0.75 + 0.25 * Math.sin(f / 4)) + pulse(f, 92, 98, 118, 135) * 0.6} />
        <Card position={card} quaternion={PUMP_DIP_Q} />
      </Plate>
      <Callout text="SKIMMER" hi="स्किमर" x={150} y={1330} toX={640} toY={1130} t={ramp(f, 50, 64)} />
      <Pill text={CARD_NUMBER} tag="COPIED" x={540} y={520} t={ramp(f, 104, 114)} />
    </AbsoluteFill>
  );
};

// ================================================================= 6 · cloned onto a blank card (21–26 s)
export const ShotClone: React.FC<S> = ({ f }) => {
  if (f < 70) {
    const cam = camAt(f, [
      { f: 0, pos: [10, 20, 44], look: [0, 7, -6], fov: 32 },
      { f: 70, pos: [6, 15, 34], look: [0, 6, 0], fov: 32 },
    ]);
    const run = ramp(f, 4, 36);
    const up = smooth((f - 38) / 22);
    const p: V3 = [-14 + 28 * run, 6.0 + 4 * up, 0 + 6 * up];
    const q = slerp(eulerQuat(0, 0, 0), faceQuat(p, cam.pos), up);
    return (
      <Plate bg="#1b1c1e">
        <Env intensity={0.45} />
        <Lights focus={[0, 0, 0]} size={40} key={1.8} />
        <CamRig {...cam} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[400, 400]} />
          <meshStandardMaterial color="#2a2b2e" roughness={0.7} />
        </mesh>
        <mesh position={[0, 60, -60]}>
          <planeGeometry args={[400, 200]} />
          <meshStandardMaterial color="#1e2023" />
        </mesh>
        <Laptop position={[0, 0, -16]} />
        <CardWriter position={[0, 0, 0]} />
        <Card blank position={p} quaternion={q} />
      </Plate>
    );
  }
  const g = f - 70;
  const cam = camAt(g, [
    { f: 0, pos: [-14, 24, 24], look: [1, 2, 0], fov: 32 },
    { f: 80, pos: [-11, 21, 20], look: [1, 2.5, 0], fov: 32 },
  ]);
  const z = swipeZ(ramp(g, 4, 34));
  return (
    <AbsoluteFill>
      <PosScene screen={g > 38 ? "approved" : "amount"} cam={cam}>
        <PosCard p={railPos(z)} q={RAIL_Q} blank />
      </PosScene>
      <Badge kind="ok" t={ramp(g, 40, 48)} x={540} y={300} size={90} />
    </AbsoluteFill>
  );
};

// ================================================================= 7 · the chip is a tiny computer (26–30 s)
const CHIP_W: V3 = [CHIP_POS[0], CHIP_POS[1], CARD.t / 2];
export const ShotChip: React.FC<S> = ({ f }) => {
  if (f < 58) {
    const cam = camAt(f, [
      { f: 0, pos: [0, 0.5, 50], look: [0, 0, 0], fov: 22 },
      { f: 18, pos: [0, 0.5, 46], look: [0, 0, 0], fov: 22 },
      { f: 58, pos: [CHIP_W[0] + 0.4, CHIP_W[1] - 0.3, 8], look: CHIP_W, fov: 26 },
    ]);
    return (
      <DarkScene cam={cam}>
        <Card position={[0, 0, 0]} rotation={[0, 0.25 * (1 - smooth(f / 50)), 0]} chipGlow={ramp(f, 26, 40)} />
      </DarkScene>
    );
  }
  const g = f - 58;
  const cam = camAt(g, [
    { f: 0, pos: [CHIP_W[0] + 0.4, CHIP_W[1] - 1.2, 5.0], look: CHIP_W, fov: 30 },
    { f: 62, pos: [CHIP_W[0] - 0.9, CHIP_W[1] - 2.4, 4.6], look: [CHIP_W[0] + 0.25, CHIP_W[1] + 0.35, 0.4], fov: 30 },
  ]);
  return (
    <AbsoluteFill>
      <DarkScene cam={cam}>
        <Card position={[0, 0, 0]} hideChip />
        <ChipModule position={CHIP_W} lift={0.9 * ramp(g, 4, 30)} dieGlow={ramp(g, 18, 40)} />
      </DarkScene>
      <Tag en="EMV CHIP" hi="एक छोटा-सा कंप्यूटर" x={540} y={330} t={ramp(g, 24, 36)} />
    </AbsoluteFill>
  );
};

// ================================================================= 8 · new code every payment (30–39 s)
export const ShotCode: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [-4, 33, 30], look: [0.5, 1, 1], fov: 32 },
    { f: 270, pos: [-2, 30, 25], look: [0.5, 1.5, 0], fov: 32 },
  ]);
  // dip in, hold, out; then tap above the reader
  const dipIn = ramp(f, 8, 40), dipOut = ramp(f, 64, 88);
  const inside = 3.4 * dipIn - 3.4 * dipOut;
  const away = 10 * (1 - dipIn) + 12 * dipOut;
  const tap = pulse(f, 104, 124, 146, 166);
  const tapP: V3 = [0, posY + 6 - 3.8 * tap, -3.5];
  const screen: PosState = f < 44 ? "amount" : f < 58 ? "processing" : f < 104 ? "approved" : f < 128 ? "processing" : "approved";
  const showTap = f > 96;
  const copyT = ramp(f, 178, 210);
  return (
    <AbsoluteFill>
      <PosScene screen={screen} cam={cam}>
        {!showTap && <PosCard p={dipPos(inside - away)} q={DIP_Q} />}
        {showTap && <PosCard p={tapP} q={TAP_Q} />}
      </PosScene>
      <Pill text="7F2A 9C41" tag="CODE" color={CYAN} x={540} y={300} t={ramp(f, 46, 56)} strike={ramp(f, 132, 146)} />
      <Pill text="B83E 1D07" tag="CODE" color={CYAN} x={540} y={420} t={ramp(f, 128, 138)} badge="ok" badgeT={ramp(f, 140, 150)} />
      {copyT > 0 && (
        <Pill
          text="B83E 1D07"
          tag="COPY"
          color="#9aa0a6"
          x={540}
          y={420 + 420 * copyT}
          t={ramp(f, 172, 180)}
          strike={ramp(f, 222, 236)}
          badge={f > 214 ? "no" : undefined}
          badgeT={ramp(f, 214, 224)}
        />
      )}
    </AbsoluteFill>
  );
};

// ================================================================= 9 · most cards in India are chip cards now (39–44 s)
export const ShotShift: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [0, 0, 58], look: [0, 0, 0], fov: 26 },
    { f: 150, pos: [0, 0, 52], look: [0, 0, 0], fov: 26 },
  ]);
  const a = smooth(f / 18), b = smooth((f - 10) / 18);
  return (
    <AbsoluteFill>
      <DarkScene cam={cam}>
        <Card position={[0, 4.6 + 3 * (1 - a), 0]} rotation={[0.05, Math.PI + 0.18 * Math.sin(f / 40), 0]} stripeGlow={ramp(f, 24, 36)} />
        <Card position={[0, -5.2 - 3 * (1 - b), 0]} rotation={[0.05, -0.18 * Math.sin(f / 40), 0]} chipGlow={ramp(f, 40, 52)} />
      </DarkScene>
      <Tag en="MOST CARDS IN INDIA TODAY" hi="आज ज़्यादातर कार्ड — चिप वाले" x={540} y={300} t={ramp(f, 60, 74)} color="#9fe6f0" />
      <Badge kind="no" t={ramp(f, 30, 40)} x={900} y={600} size={84} />
      <Badge kind="ok" t={ramp(f, 46, 56)} x={900} y={1320} size={84} />
      <div style={{ position: "absolute", left: 0, width: 1080, top: 1595, textAlign: "center", opacity: ramp(f, 48, 60), fontFamily: IN, fontWeight: 700, fontSize: 38, letterSpacing: 4, color: "#c9f6fc" }}>
        CHIP + PIN
      </div>
      <div style={{ position: "absolute", left: 0, width: 1080, top: 840, textAlign: "center", opacity: ramp(f, 34, 46), fontFamily: IN, fontWeight: 700, fontSize: 38, letterSpacing: 4, color: "#ff9a8f" }}>
        STRIPE ONLY
      </div>
    </AbsoluteFill>
  );
};

// ================================================================= 10 · stripe on the way out (44–49 s)
export const ShotNoStripe: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [0, 1.5, 50], look: [0, 0.6, 0], fov: 22 },
    { f: 150, pos: [0, 1.1, 44], look: [0, 0.6, 0], fov: 22 },
  ]);
  const gone = ramp(f, 40, 92);
  return (
    <AbsoluteFill>
      <DarkScene cam={cam}>
        <Card position={[0, -1, 0]} rotation={[0.05, Math.PI + 0.1 * Math.sin(f / 50), 0]} stripe={1 - gone} />
      </DarkScene>
      <Pill text="2033" tag="NO STRIPE BY" color={CYAN} x={540} y={600} t={ramp(f, 70, 82)} />
    </AbsoluteFill>
  );
};

// ================================================================= 11 · swipe = chip unused (49–54 s)
export const ShotUnused: React.FC<S> = ({ f }) => {
  if (f < 48) {
    const cam = camAt(f, [
      { f: 0, pos: [0, 1.5, 46], look: [0, 0.6, 0], fov: 22 },
      { f: 48, pos: [0, 1.4, 42], look: [0, 0.7, 0], fov: 22 },
    ]);
    return (
      <DarkScene cam={cam}>
        <Card position={[0, -1, 0]} rotation={[0.05, Math.PI, 0]} stripe={ramp(f, 2, 18)} stripeGlow={ramp(f, 16, 28)} />
      </DarkScene>
    );
  }
  const g = f - 48;
  const cam = camAt(g, [
    { f: 0, pos: [-9, 30, 26], look: [0.5, 1, 0], fov: 32 },
    { f: 34, pos: [-8, 30, 25], look: [0.8, 1.5, 0], fov: 32 },
    { f: 102, pos: [-13, 40, 36], look: [1, 4, 2], fov: 32 },
  ]);
  const swipe = ramp(g, 2, 34);
  const lift = smooth((g - 36) / 22);
  const float = floatAt(cam.pos, [1, 4, 2]);
  const p = mix3(W3(railPos(swipeZ(1))), float, lift);
  const q = slerp(qPos(RAIL_Q), faceQuat(float, cam.pos), lift);
  return (
    <AbsoluteFill>
      <PosScene screen="approved" cam={cam}>
        <Card position={lift > 0 ? p : W3(railPos(swipeZ(swipe)))} quaternion={lift > 0 ? q : qPos(RAIL_Q)} />
      </PosScene>
      <Badge kind="no" t={ramp(g, 60, 70)} x={300} y={905} size={86} />
      <Tag en="CHIP NOT USED" hi="चिप का इस्तेमाल नहीं" x={540} y={1540} t={ramp(g, 64, 76)} color="#ff9a8f" />
    </AbsoluteFill>
  );
};

// ================================================================= 12 · dip or tap instead (54–59 s)
export const ShotDip: React.FC<S> = ({ f }) => {
  const cam = camAt(f, [
    { f: 0, pos: [-3, 25, 16], look: [0, 2, -2], fov: 32 },
    { f: 60, pos: [-5, 29, 24], look: [0.5, 1.5, 1], fov: 32 },
    { f: 150, pos: [-4, 28, 23], look: [0.5, 1.5, 1], fov: 32 },
  ]);
  const toward = pulse(f, 14, 34, 42, 58); // hesitates at the swipe rail...
  const dipIn = ramp(f, 62, 96); // ...then dips instead
  const screen: PosState = f < 96 ? "swipe" : f < 108 ? "processing" : "approved";
  return (
    <AbsoluteFill>
      <PosScene screen={screen} cam={cam}>
        {f < 60 ? (
          <PosCard p={[railPos(9)[0] + 3 - 2.2 * toward, railPos(9)[1] + 2, 12 - 2 * toward]} q={RAIL_Q} />
        ) : (
          <PosCard p={dipPos(3.4 * dipIn - 10 * (1 - dipIn))} q={DIP_Q} />
        )}
      </PosScene>
      <Badge kind="ok" t={ramp(f, 110, 120)} x={540} y={300} size={96} />
      <Tag en="DIP  ·  TAP" hi="कार्ड डालें या टैप करें" x={540} y={1540} t={ramp(f, 64, 78)} />
    </AbsoluteFill>
  );
};

// ================================================================= 13 · chip error at the pump → use another machine (59–63.5 s)
export const ShotPumpErr: React.FC<S> = ({ f }) => {
  const second = f >= 76;
  const off = second ? 95 : 0;
  const cam = second
    ? camAt(f, [
        { f: 76, pos: [off - 6, 14, 92], look: [off - 8, 8, 0], fov: 26 },
        { f: 135, pos: [off - 5, 13, 84], look: [off - 8, 7, 0], fov: 26 },
      ])
    : camAt(f, [
        { f: 0, pos: [-10, 22, 78], look: [-12, 13, 0], fov: 26 },
        { f: 76, pos: [-8, 20, 70], look: [-11, 12, 0], fov: 26 },
      ]);
  const ins = ramp(f, 82, 104);
  return (
    <AbsoluteFill style={{ filter: `blur(${pulse(f, 68, 76, 76, 84) * 22}px)` }}>
      <Plate bg="#cfccc5">
        <Env intensity={0.65} />
        <Lights focus={[off, 0, 0]} size={60} />
        <CamRig {...cam} />
        <mesh position={[0, 0, -40]}>
          <planeGeometry args={[800, 400]} />
          <meshStandardMaterial color="#cbc8c1" roughness={0.9} />
        </mesh>
        <Pump screen="error" />
        <group position={[95, 0, 0]}>
          <Pump screen={ins > 0.9 ? "approved" : "insert"} amount="0.00" litres="0.00" />
        </group>
        {second && <Card position={[SLOT[0] + 95, SLOT[1], SLOT[2] + CARD.w / 2 + 9 * (1 - ins) - 3.2 * ins]} quaternion={DIP_Q} />}
      </Plate>
      {!second && <Badge kind="no" t={ramp(f, 14, 24)} x={900} y={420} size={92} />}
      {second && <Badge kind="ok" t={ramp(f, 104, 112)} x={540} y={380} size={96} />}
      {second && <Tag en="USE ANOTHER MACHINE" hi="दूसरी मशीन इस्तेमाल करें" x={540} y={1560} t={ramp(f, 92, 104)} />}
    </AbsoluteFill>
  );
};

// ================================================================= 14 · outro
export const ShotOutro: React.FC<S> = ({ f }) => {
  const cam = { pos: [0, 0.3, 46] as V3, look: [0, 0, 0] as V3, fov: 22 };
  const logo = ramp(f, 16, 34);
  const streak = interpolate(f, [12, 36], [-0.4, 1.4], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ filter: `brightness(${1 - 0.7 * logo}) blur(${logo * 6}px)` }}>
        <DarkScene cam={cam}>
          <Card position={[0, 0, 0]} rotation={[0.08, -0.6 + f * 0.035, 0]} />
        </DarkScene>
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 905, left: `${streak * 100 - 30}%`, width: "60%", height: 6, background: "linear-gradient(90deg, transparent, #C0010F, #ff6a5a, #C0010F, transparent)", boxShadow: "0 0 40px 8px #C0010F", opacity: 1 - ramp(f, 38, 50) }} />
      <div style={{ position: "absolute", top: 640, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", opacity: logo, transform: `scale(${1.08 - 0.08 * logo})` }}>
        <Img src={staticFile("debit/logo/justknowit-white.png")} style={{ width: 620 }} />
        <div style={{ width: 240 * logo, height: 6, background: "#C0010F", margin: "34px 0 26px", boxShadow: "0 0 18px #C0010F" }} />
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
export { RED_GLOW };
