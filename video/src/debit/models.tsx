// Reusable 3D assets (units: cm). One card model is used in every shot.
import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import {
  CARD, CYAN, PosState, PumpScreen, RED_GLOW, cardBackTex, cardFrontTex, cassetteLabelTex, chipTex, dieTex,
  glowRectTex, laptopScreenTex, once, posScreenTex, pumpDisplayTex, pumpScreenTex,
} from "./tex";
import { HI, IN } from "./fonts";

type GProps = React.JSX.IntrinsicElements["group"];

const roundedShape = (w: number, h: number, r: number) => {
  const s = new THREE.Shape();
  const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
};
/** ShapeGeometry with UVs normalised to the shape's bounds */
const faceGeo = (w: number, h: number, r: number) => {
  const g = new THREE.ShapeGeometry(roundedShape(w, h, r), 12);
  const uv = g.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / w + 0.5, uv.getY(i) / h + 0.5);
  return g;
};

const cardGeo = () =>
  once("cardGeo", () => ({
    body: new THREE.ExtrudeGeometry(roundedShape(CARD.w, CARD.h, CARD.r), { depth: CARD.t, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 2, curveSegments: 12 }).translate(0, 0, -CARD.t / 2),
    face: faceGeo(CARD.w, CARD.h, CARD.r),
    chip: new RoundedBoxGeometry(1.16, 0.95, 0.02, 2, 0.12),
  }));

const mats = () =>
  once("mats", () => {
    const front = (v: "navy" | "blank") =>
      new THREE.MeshPhysicalMaterial({ map: cardFrontTex(v), bumpMap: cardFrontTex(v), bumpScale: 1.2, roughness: v === "navy" ? 0.55 : 0.6, clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 0.4, color: v === "navy" ? "#b4bed4" : "#ffffff" });
    return {
      front: front("navy"),
      frontBlank: front("blank"),
      back: new THREE.MeshPhysicalMaterial({ map: cardBackTex(), bumpMap: cardBackTex(), bumpScale: 0.6, roughness: 0.55, clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 0.4, color: "#b4bed4" }),
      edge: new THREE.MeshStandardMaterial({ color: "#22355c", roughness: 0.3, metalness: 0.35 }),
      edgeBlank: new THREE.MeshStandardMaterial({ color: "#e9e7e0", roughness: 0.5 }),
      backBlank: new THREE.MeshStandardMaterial({ color: "#ecebe6", roughness: 0.6 }),
      stripe: new THREE.MeshPhysicalMaterial({ color: "#0a0a0b", roughness: 0.22, clearcoat: 0.8, clearcoatRoughness: 0.15, transparent: true }),
      chip: new THREE.MeshPhysicalMaterial({ map: chipTex(), metalness: 1, roughness: 0.28, color: "#ffffff" }),
      dark: new THREE.MeshStandardMaterial({ color: "#232527", roughness: 0.42, metalness: 0.1 }),
      darker: new THREE.MeshStandardMaterial({ color: "#121314", roughness: 0.35 }),
      key: new THREE.MeshStandardMaterial({ color: "#e9e9e4", roughness: 0.45 }),
      light: new THREE.MeshStandardMaterial({ color: "#dedcd6", roughness: 0.55 }),
      glass: new THREE.MeshPhysicalMaterial({ color: "#0d0f10", roughness: 0.08, clearcoat: 1 }),
    };
  });

// ------------------------------------------------------------------ glow
/** additive outline plane; w/h = the box it surrounds */
export const Glow: React.FC<{ w: number; h: number; color?: string; opacity: number } & GProps> = ({ w, h, color = RED_GLOW, opacity, ...p }) => {
  const { tex, padFrac } = glowRectTex(color, w / h);
  const sw = w / (1 - 2 * padFrac[0]), sh = h / (1 - 2 * padFrac[1]);
  if (opacity <= 0.001) return null;
  return (
    <mesh {...p} renderOrder={10}>
      <planeGeometry args={[sw, sh]} />
      <meshBasicMaterial map={tex} transparent opacity={opacity} blending={THREE.AdditiveBlending} depthWrite={false} depthTest={false} toneMapped={false} />
    </mesh>
  );
};

// ------------------------------------------------------------------ card
export const STRIPE_Y = CARD.h / 2 - 1.195; // centre of the mag stripe (card coords)
export const CHIP_POS: [number, number] = [-CARD.w / 2 + 1.575, CARD.h / 2 - 2.375];

export const Card: React.FC<{ blank?: boolean; hideChip?: boolean; stripe?: number; stripeGlow?: number; cardGlow?: number; chipGlow?: number; chipLift?: number } & GProps> = ({
  blank = false, hideChip = false, stripe = 1, stripeGlow = 0, cardGlow = 0, chipGlow = 0, chipLift = 0, ...p
}) => {
  const g = cardGeo();
  const m = mats();
  const stripeMat = useMemo(() => m.stripe.clone(), [m]);
  stripeMat.opacity = stripe;
  return (
    <group {...p}>
      <mesh geometry={g.body} material={blank ? m.edgeBlank : m.edge} castShadow receiveShadow />
      <mesh geometry={g.face} material={blank ? m.frontBlank : m.front} position={[0, 0, CARD.t / 2 + 0.009]} />
      <mesh geometry={g.face} material={blank ? m.backBlank : m.back} position={[0, 0, -CARD.t / 2 - 0.009]} rotation={[0, Math.PI, 0]} />
      {stripe > 0.01 && (
        <mesh material={stripeMat} position={[0, STRIPE_Y, -CARD.t / 2 - 0.016]} rotation={[0, Math.PI, 0]}>
          <planeGeometry args={[CARD.w - 0.02, 1.27]} />
        </mesh>
      )}
      {!blank && !hideChip && <mesh geometry={g.chip} material={m.chip} position={[CHIP_POS[0], CHIP_POS[1], CARD.t / 2 + 0.012 + chipLift]} />}
      <Glow w={CARD.w + 0.25} h={1.5} opacity={stripeGlow} position={[0, STRIPE_Y, -CARD.t / 2 - 0.05]} rotation={[0, Math.PI, 0]} />
      <Glow w={CARD.w + 0.5} h={CARD.h + 0.5} opacity={cardGlow} position={[0, 0, CARD.t / 2 + 0.05]} />
      <Glow w={1.45} h={1.25} color={CYAN} opacity={chipGlow} position={[CHIP_POS[0], CHIP_POS[1], CARD.t / 2 + 0.06 + chipLift]} />
    </group>
  );
};

/** exploded chip module: contact plate lifts away, silicon die + bond wires below */
export const ChipModule: React.FC<{ lift: number; dieGlow: number } & GProps> = ({ lift, dieGlow, ...p }) => {
  const m = mats();
  const dieMat = useMemo(() => new THREE.MeshStandardMaterial({ map: dieTex(), emissiveMap: dieTex(), emissive: new THREE.Color("#ffffff"), roughness: 0.3, metalness: 0.2 }), []);
  dieMat.emissiveIntensity = 0.15 + dieGlow * 1.3;
  const wires = useMemo(() => {
    const out: THREE.TubeGeometry[] = [];
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + 0.3;
      const from = new THREE.Vector3(Math.cos(a) * 0.36, Math.sin(a) * 0.32, 0.03);
      const to = new THREE.Vector3(Math.cos(a) * 0.5, Math.sin(a) * 0.4, 0.0);
      const mid = from.clone().lerp(to, 0.5).add(new THREE.Vector3(0, 0, 0.12));
      out.push(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(from, mid, to), 16, 0.006, 6));
    }
    return out;
  }, []);
  const gold = useMemo(() => new THREE.MeshStandardMaterial({ color: "#e0b85a", metalness: 1, roughness: 0.25 }), []);
  return (
    <group {...p}>
      <mesh geometry={cardGeo().chip} material={m.chip} position={[0.55 * lift, 0.75 * lift, 0.012 + 0.9 * lift]} rotation={[-0.5 * lift, 0.35 * lift, 0]} />
      <mesh position={[0, 0, 0.0]} material={dieMat}>
        <boxGeometry args={[0.8, 0.72, 0.04]} />
      </mesh>
      {lift > 0.02 && wires.map((w, i) => <mesh key={i} geometry={w} material={gold} position={[0, 0, Math.min(lift, 0.15) * 0.3]} />)}
      <mesh position={[0, 0, -0.03]}>
        <boxGeometry args={[1.12, 0.92, 0.02]} />
        <meshStandardMaterial color="#26341f" roughness={0.6} />
      </mesh>
    </group>
  );
};

// ------------------------------------------------------------------ POS terminal
const keyTex = (label: string, bg: string, fg: string) =>
  once("key" + label + bg, () => {
    const c = document.createElement("canvas");
    c.width = c.height = 128;
    const g = c.getContext("2d")!;
    g.fillStyle = bg;
    g.fillRect(0, 0, 128, 128);
    g.fillStyle = fg;
    g.font = `600 64px ${IN}`;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(label, 64, 68);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });
const contactlessTex = (color: string) =>
  once("cl" + color, () => {
    const c = document.createElement("canvas");
    c.width = c.height = 128;
    const g = c.getContext("2d")!;
    g.strokeStyle = color;
    g.lineWidth = 8;
    g.lineCap = "round";
    for (let i = 0; i < 4; i++) {
      g.beginPath();
      g.arc(30, 64, 14 + i * 16, -0.65, 0.65);
      g.stroke();
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });

export const POS_DIM = { w: 8.2, h: 2.6, l: 17 }; // x, y (height), z (length; +z towards customer)
/** handheld Indian-market POS: colour screen, 4×3 keypad, red/yellow/green row, side swipe rail, front chip slot */
export const POS: React.FC<{ screen: PosState; amount?: string; glowScreen?: number; ghost?: number; pinsGlow?: number } & GProps> = ({ screen, amount, ghost = 0, pinsGlow = 0, ...p }) => {
  const m = mats();
  const bodyMat = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#232527", roughness: 0.42, metalness: 0.1, transparent: true, clearcoat: 0.3 }), []);
  bodyMat.opacity = 1 - 0.8 * ghost;
  bodyMat.depthWrite = ghost < 0.05;
  const geo = useMemo(
    () => ({
      body: new RoundedBoxGeometry(POS_DIM.w, POS_DIM.h, POS_DIM.l, 4, 0.9),
      key: new RoundedBoxGeometry(1.55, 0.36, 1.0, 2, 0.14),
      rail: new RoundedBoxGeometry(1.1, 2.4, 10.5, 3, 0.3),
    }),
    [],
  );
  const scr = posScreenTex(screen, amount);
  const keys: [string, number, number][] = [];
  const labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"];
  labels.forEach((l, i) => keys.push([l, (i % 3) - 1, Math.floor(i / 3)]));
  const top = POS_DIM.h / 2;
  return (
    <group {...p}>
      <mesh geometry={geo.body} material={bodyMat} castShadow={ghost < 0.05} receiveShadow />
      {ghost > 0.01 && (
        <group position={[0, -0.25, POS_DIM.l / 2 - 3.2]}>
          {/* card guide + 8 spring contact pins that meet the chip pads */}
          <mesh position={[0, -0.25, 0]}>
            <boxGeometry args={[6, 0.12, 6.2]} />
            <meshStandardMaterial color="#5b6068" metalness={0.6} roughness={0.4} transparent opacity={ghost} />
          </mesh>
          <mesh position={[0, -0.6, -0.5]}>
            <boxGeometry args={[6.4, 0.5, 7]} />
            <meshStandardMaterial color="#1f5a3a" roughness={0.5} transparent opacity={ghost} />
          </mesh>
          {Array.from({ length: 8 }).map((_, i) => (
            <mesh key={i} position={[0.32 - 0.38 + (i % 2) * 0.76, 0.22, 1.0 + Math.floor(i / 2) * 0.3]} rotation={[0.5, 0, 0]}>
              <boxGeometry args={[0.12, 0.5, 0.06]} />
              <meshStandardMaterial color="#e0b85a" metalness={1} roughness={0.25} emissive="#4fd8ea" emissiveIntensity={pinsGlow * 2} transparent opacity={ghost} />
            </mesh>
          ))}
        </group>
      )}
      {/* screen bezel + lit screen */}
      <mesh position={[0, top - 0.02, -4.6]} material={m.glass}>
        <boxGeometry args={[6.6, 0.1, 5.2]} />
      </mesh>
      <mesh position={[0, top + 0.035, -4.6]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[6.0, 4.4]} />
        <meshBasicMaterial map={scr} toneMapped={false} color="#e8e8e8" />
      </mesh>
      {/* contactless mark above the screen */}
      <mesh position={[0, top + 0.01, -7.75]} rotation={[-Math.PI / 2, 0, Math.PI / 2]}>
        <planeGeometry args={[0.9, 0.9]} />
        <meshBasicMaterial map={contactlessTex("#9a9c98")} transparent toneMapped={false} />
      </mesh>
      {/* contactless status LEDs: light up green on approval */}
      {[-1.5, -0.5, 0.5, 1.5].map((x, i) => {
        const on = screen === "approved" ? 1 : screen === "processing" && i === 0 ? 1 : 0;
        return (
          <mesh key={x} position={[x, top + 0.02, -6.85]} rotation={[-Math.PI / 2, 0, 0]}>
            <circleGeometry args={[0.17, 16]} />
            <meshBasicMaterial color={on ? (screen === "approved" ? "#3dff8a" : "#ffd23a") : "#2e3134"} toneMapped={false} />
          </mesh>
        );
      })}
      {/* keypad */}
      {keys.map(([l, cx, r]) => (
        <mesh key={l} geometry={geo.key} position={[cx * 2.0, top + 0.12, -0.7 + r * 1.42]} castShadow>
          <meshStandardMaterial attach="material" map={keyTex(l, "#ecebe6", "#2b2b2b")} roughness={0.45} />
        </mesh>
      ))}
      {[["#d9463b", "✕"], ["#e8bf3a", "<"], ["#3aa85f", "O"]].map(([col], i) => (
        <mesh key={col} geometry={geo.key} position={[(i - 1) * 2.0, top + 0.12, -0.7 + 4 * 1.42 + 0.1]} castShadow>
          <meshStandardMaterial color={col} roughness={0.4} />
        </mesh>
      ))}
      {/* side swipe rail with slot */}
      <group position={[POS_DIM.w / 2 + 0.2, 0.35, -1]}>
        <mesh geometry={geo.rail} material={m.dark} position={[0.25, 0, 0]} castShadow />
        <mesh position={[0.25, 0.9, 0]} material={m.darker}>
          <boxGeometry args={[0.16, 0.8, 10.3]} />
        </mesh>
      </group>
      {/* chip slot at the customer end */}
      <mesh position={[0, -0.25, POS_DIM.l / 2 - 0.02]} material={m.darker}>
        <boxGeometry args={[6.0, 0.22, 0.1]} />
      </mesh>
      {/* cable */}
      <mesh position={[0, 0, -POS_DIM.l / 2 - 1.5]} rotation={[Math.PI / 2, 0, 0]} material={m.darker}>
        <cylinderGeometry args={[0.28, 0.28, 3.2, 12]} />
      </mesh>
    </group>
  );
};


/** brushed stainless: fine horizontal streaks (used as colour + roughness) */
const brushedTex = () =>
  once("brushed", () => {
    const c = document.createElement("canvas");
    c.width = c.height = 512;
    const g = c.getContext("2d")!;
    g.fillStyle = "#9a9ea3";
    g.fillRect(0, 0, 512, 512);
    let s = 7;
    for (let i = 0; i < 2600; i++) {
      s = (s * 16807) % 2147483647;
      const y = (s % 5120) / 10, v = 130 + (s % 70);
      g.fillStyle = `rgba(${v},${v + 3},${v + 7},0.35)`;
      g.fillRect(((s >> 3) % 512) - 200, y, 160 + (s % 300), 1);
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(2, 2);
    return t;
  });
/** unbranded dispenser header light box */
const headerTex = () =>
  once("pumpHeader", () => {
    const c = document.createElement("canvas");
    c.width = 1024;
    c.height = 300;
    const g = c.getContext("2d")!;
    const gr = g.createLinearGradient(0, 0, 0, 300);
    gr.addColorStop(0, "#ffffff");
    gr.addColorStop(1, "#e9edf2");
    g.fillStyle = gr;
    g.fillRect(0, 0, 1024, 300);
    g.fillStyle = "#ff7a1f";
    g.fillRect(0, 252, 1024, 48);
    g.fillStyle = "#1c2f5e";
    g.font = `800 110px ${IN}`;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("PETROL", 512, 100);
    g.font = `700 70px ${HI}`;
    g.fillStyle = "#3a4a6e";
    g.fillText("पेट्रोल · डीज़ल", 512, 200);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });

// ------------------------------------------------------------------ petrol pump
/** generic Indian fuel dispenser front: read-out panel, card terminal, slot, nozzle holster. No oil-company branding. */
export const Pump: React.FC<{ screen: PumpScreen; amount?: string; litres?: string; door?: number; skimmerGlow?: number; cabinet?: string } & GProps> = ({
  screen, amount = "0.00", litres = "0.00", door = 0, skimmerGlow = 0, cabinet = "#dedcd6", ...p
}) => {
  const m = mats();
  const keyGeo = useMemo(() => new RoundedBoxGeometry(1.5, 1.2, 0.5, 2, 0.18), []);
  const panelMat = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#454a50", roughness: 0.34, metalness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.25 }), []);
  const P = useMemo(() => {
    const br = brushedTex();
    return {
      enamel: new THREE.MeshPhysicalMaterial({ color: cabinet, roughness: 0.32, metalness: 0.05, clearcoat: 1, clearcoatRoughness: 0.12 }),
      steel: new THREE.MeshStandardMaterial({ map: br, roughnessMap: br, color: "#d7dade", metalness: 0.85, roughness: 0.42 }),
      graphite: new THREE.MeshStandardMaterial({ color: "#2b2e32", roughness: 0.55, metalness: 0.3 }),
      chrome: new THREE.MeshStandardMaterial({ color: "#e8ebee", metalness: 1, roughness: 0.14 }),
      rubber: new THREE.MeshStandardMaterial({ color: "#151617", roughness: 0.75 }),
      orange: new THREE.MeshStandardMaterial({ color: "#ff7a1f", roughness: 0.4, emissive: "#ff5a00", emissiveIntensity: 0.25 }),
      header: new THREE.MeshStandardMaterial({ map: headerTex(), emissiveMap: headerTex(), emissive: "#ffffff", emissiveIntensity: 0.9, roughness: 0.3 }),
    };
  }, [cabinet]);
  const geo = useMemo(
    () => ({
      lower: new RoundedBoxGeometry(70, 112, 16, 4, 2.2),
      upper: new RoundedBoxGeometry(66, 78, 15, 4, 2.2),
      plinth: new RoundedBoxGeometry(76, 14, 22, 3, 1.5),
      header: new RoundedBoxGeometry(72, 30, 18, 4, 2.5),
      handle: new RoundedBoxGeometry(3.2, 9, 4.6, 3, 1.2),
      hose: new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(36, 120, -6), new THREE.Vector3(44, 80, 4), new THREE.Vector3(43, 20, 10), new THREE.Vector3(38, -14, 9), new THREE.Vector3(33, -8, 6)]), 64, 1.1, 14, false),
    }),
    [],
  );
  return (
    <group {...p}>
      {/* cabinet: graphite plinth, brushed-steel lower body, enamel column, orange band, lit header */}
      <mesh geometry={geo.plinth} material={P.graphite} position={[0, -53, -6]} receiveShadow castShadow />
      <mesh geometry={geo.lower} material={P.steel} position={[0, 10, -8]} receiveShadow castShadow />
      <mesh geometry={geo.upper} material={P.enamel} position={[0, 105, -8.5]} receiveShadow castShadow />
      <mesh material={P.orange} position={[0, 67, -0.2]}>
        <boxGeometry args={[70.4, 2.2, 0.6]} />
      </mesh>
      <mesh material={P.graphite} position={[0, 64.6, -0.3]}>
        <boxGeometry args={[70.4, 1.2, 0.5]} />
      </mesh>
      <mesh geometry={geo.header} material={P.graphite} position={[0, 160, -7]} castShadow />
      <mesh material={P.header} position={[0, 160, 2.05]}>
        <planeGeometry args={[66, 24]} />
      </mesh>
      {[-35.3, 35.3].map((x) => (
        <mesh key={x} material={P.graphite} position={[x, 40, -8]}>
          <boxGeometry args={[1.4, 170, 16.4]} />
        </mesh>
      ))}
      {/* recessed graphite fascia that carries the read-out and the terminal */}
      <mesh material={P.graphite} position={[0, 12, 0.02]}>
        <boxGeometry args={[66, 70, 0.4]} />
      </mesh>
      {/* chrome bezel round the read-out */}
      <mesh material={P.chrome} position={[16, 30, 0.1]}>
        <boxGeometry args={[27.6, 23.6, 0.5]} />
      </mesh>
      {/* nozzle, boot and hose */}
      <mesh material={P.rubber} position={[33, -6, 3]}>
        <boxGeometry args={[6, 12, 6]} />
      </mesh>
      <mesh geometry={geo.handle} material={P.rubber} position={[33, -3, 6.5]} rotation={[0.2, 0, 0]} />
      <mesh material={P.chrome} position={[33, 3.5, 8.5]} rotation={[0.9, 0, 0]}>
        <cylinderGeometry args={[0.55, 0.65, 8, 16]} />
      </mesh>
      <mesh geometry={geo.hose} material={P.rubber} castShadow />
      {/* read-out */}
      <mesh position={[16, 30, 0.2]}>
        <planeGeometry args={[26, 22]} />
        <meshBasicMaterial map={pumpDisplayTex(amount, litres)} toneMapped={false} color="#dddddd" />
      </mesh>
      {/* card terminal: a hinged door (pivot on its left edge) over an internal tray */}
      <group position={[-12, 6, 0]}>
        {/* internal tray, visible when the door opens */}
        {door > 0.01 && (
          <group>
            <mesh position={[0, 0, 0.3]}>
              <boxGeometry args={[29, 43, 0.4]} />
              <meshStandardMaterial color="#1a1c1e" roughness={0.7} />
            </mesh>
            {/* genuine card reader */}
            <mesh position={[7.5, -4, 1.0]}>
              <boxGeometry args={[10, 2.6, 1.0]} />
              <meshStandardMaterial color="#8d9196" metalness={0.7} roughness={0.35} />
            </mesh>
            {/* controller PCB */}
            <mesh position={[-4, 4, 0.6]}>
              <boxGeometry args={[18, 14, 0.2]} />
              <meshStandardMaterial color="#163d2c" roughness={0.45} metalness={0.2} />
            </mesh>
            {Array.from({ length: 22 }).map((_, i) => {
              const x = -12 + (i % 6) * 3.1 + ((i * 7) % 3) * 0.3, y = -1.5 + Math.floor(i / 6) * 3.2;
              const big = i % 5 === 0;
              return (
                <mesh key={i} position={[x, y, 0.78]}>
                  <boxGeometry args={[big ? 2.2 : 0.9 + (i % 3) * 0.3, big ? 2.2 : 0.6, 0.25]} />
                  <meshStandardMaterial color={i % 4 === 1 ? "#b08a3a" : "#121314"} metalness={i % 4 === 1 ? 0.8 : 0.2} roughness={0.4} />
                </mesh>
              );
            })}
            {Array.from({ length: 7 }).map((_, i) => (
              <mesh key={"t" + i} position={[-4, -2.2 + i * 1.9, 0.72]}>
                <boxGeometry args={[17, 0.08, 0.02]} />
                <meshBasicMaterial color="#c9a24a" />
              </mesh>
            ))}
            {/* the skimmer piggy-backed on the reader */}
            <group position={[7.5, -6.6, 1.25]}>
              <mesh>
                <boxGeometry args={[7, 2.4, 1.3]} />
                <meshStandardMaterial color="#0c0c0c" roughness={0.35} emissive="#ff3b2e" emissiveIntensity={0.25 * skimmerGlow} />
              </mesh>
              <mesh position={[2.3, 0.5, 0.67]}>
                <circleGeometry args={[0.28, 16]} />
                <meshBasicMaterial color="#4aa3ff" toneMapped={false} />
              </mesh>
            </group>
            {/* ribbon wires: reader → skimmer */}
            <mesh position={[3.6, -5.3, 1.2]} rotation={[0, 0, 0.6]}>
              <boxGeometry args={[0.6, 2.6, 0.1]} />
              <meshStandardMaterial color="#d84a2a" roughness={0.5} />
            </mesh>
          </group>
        )}
        <group position={[-15, 0, 0]} rotation={[0, -door * 1.75, 0]}>
          <group position={[15, 0, 0]}>
            <mesh position={[0, 0, 0.6]} material={panelMat}>
              <boxGeometry args={[30, 44, 1.2]} />
            </mesh>
            <mesh position={[0, 12, 1.32]}>
              <planeGeometry args={[13, 9.5]} />
              <meshBasicMaterial map={pumpScreenTex(screen)} toneMapped={false} color="#e4e4e4" />
            </mesh>
            <mesh position={[0, 12, 1.22]} material={m.glass}>
              <boxGeometry args={[14.4, 10.9, 0.1]} />
            </mesh>
            {["1", "2", "3", "✕", "4", "5", "6", "<", "7", "8", "9", "", "*", "0", "#", "✓"].map((l, i) => (
              <mesh key={i} geometry={keyGeo} position={[-9 + (i % 4) * 2.0, -2 - Math.floor(i / 4) * 1.7, 1.4]} castShadow>
                <meshStandardMaterial attach="material" map={keyTex(l, i % 4 === 3 ? ["#c8463c", "#d8b23a", "#8d9196", "#3a9a5a"][Math.floor(i / 4)] : "#c4c8cc", "#1d1f22")} metalness={0.75} roughness={0.3} />
              </mesh>
            ))}
            {/* chrome frame round the terminal door */}
            <mesh position={[0, 0, 0.1]} material={P.chrome}>
              <boxGeometry args={[31, 45, 0.6]} />
            </mesh>
            <mesh position={[7.5, -4, 1.6]} material={m.darker}>
              <boxGeometry args={[9.6, 1.6, 1.0]} />
            </mesh>
            <mesh position={[7.5, -4, 2.12]}>
              <boxGeometry args={[8.9, 0.22, 0.05]} />
              <meshBasicMaterial color="#0a0a0a" />
            </mesh>
            <mesh position={[7.5, -2.9, 2.12]}>
              <boxGeometry args={[6, 0.12, 0.05]} />
              <meshBasicMaterial color="#9fe3ff" toneMapped={false} />
            </mesh>
            <mesh position={[7.5, -12, 1.25]}>
              <planeGeometry args={[3.4, 3.4]} />
              <meshBasicMaterial map={contactlessTex("#d8d8d4")} transparent toneMapped={false} />
            </mesh>
          </group>
        </group>
      </group>
    </group>
  );
};

// ------------------------------------------------------------------ crooks' kit
export const Laptop: React.FC<GProps> = (p) => {
  const m = mats();
  return (
    <group {...p}>
      <mesh position={[0, 0.8, 0]} material={m.dark} castShadow receiveShadow>
        <boxGeometry args={[32, 1.6, 22]} />
      </mesh>
      <mesh position={[0, 1.62, 1]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[28, 10]} />
        <meshStandardMaterial color="#141516" roughness={0.6} />
      </mesh>
      <mesh position={[0, 1.62, 8]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[10, 5]} />
        <meshStandardMaterial color="#2c2e30" roughness={0.3} />
      </mesh>
      <group position={[0, 1.6, -11]} rotation={[-0.25, 0, 0]}>
        <mesh position={[0, 10.5, -0.5]} material={m.dark} castShadow>
          <boxGeometry args={[32, 21, 1]} />
        </mesh>
        <mesh position={[0, 10.8, 0.02]}>
          <planeGeometry args={[29.5, 18.4]} />
          <meshBasicMaterial map={laptopScreenTex()} toneMapped={false} />
        </mesh>
      </group>
    </group>
  );
};

/** magstripe reader/writer (swipe groove on top) */
export const CardWriter: React.FC<GProps> = (p) => {
  const m = mats();
  const geo = useMemo(() => new RoundedBoxGeometry(22, 4.2, 4.6, 3, 0.8), []);
  return (
    <group {...p}>
      <mesh geometry={geo} material={m.dark} position={[0, 2.1, 0]} castShadow receiveShadow />
      <mesh position={[0, 3.9, 0]} material={m.darker}>
        <boxGeometry args={[22.1, 1.2, 0.25]} />
      </mesh>
      <mesh position={[9.5, 2.6, 2.32]}>
        <circleGeometry args={[0.25, 16]} />
        <meshBasicMaterial color="#47e07a" toneMapped={false} />
      </mesh>
    </group>
  );
};

export const Cassette: React.FC<GProps> = (p) => {
  const m = mats();
  return (
    <group {...p}>
      <mesh material={m.darker} castShadow>
        <boxGeometry args={[10, 6.3, 1.2]} />
      </mesh>
      <mesh position={[0, 0, 0.61]}>
        <planeGeometry args={[10, 6.2]} />
        <meshStandardMaterial map={cassetteLabelTex()} roughness={0.55} />
      </mesh>
      {[-2.2, 2.2].map((x) => (
        <mesh key={x} position={[x, -0.25, 0.63]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.5, 0.5, 0.05, 6]} />
          <meshStandardMaterial color="#efefef" />
        </mesh>
      ))}
      {/* exposed tape along the bottom edge */}
      <mesh position={[0, -2.75, 0.3]}>
        <boxGeometry args={[6.4, 0.5, 0.6]} />
        <meshStandardMaterial color="#3a2a22" roughness={0.3} />
      </mesh>
    </group>
  );
};
