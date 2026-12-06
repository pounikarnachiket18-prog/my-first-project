// Premium-pass visual systems: gradient environments, exploded card, magnetic
// domains, data packets/paths, payment-network map, petrol forecourt, stripe peel.
import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { CARD, CYAN, cardBackTex, cardFrontTex, chipTex, dieTex, once, rng } from "./tex";
import { CHIP_POS, STRIPE_Y } from "./models";
import { H, V3, W, clamp01 } from "./timeline";

// ------------------------------------------------------------------ projection (2D labels track 3D points)
export type Cam = { pos: V3; look: V3; fov?: number };
export const projector = (cam: Cam) => {
  const c = new THREE.PerspectiveCamera(cam.fov ?? 30, W / H, 0.5, 4000);
  c.position.set(...cam.pos);
  c.lookAt(...cam.look);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  return (p: V3): [number, number] => {
    const v = new THREE.Vector3(...p).project(c);
    return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H];
  };
};
/** transform a point given in a group's local space (position + euler) to world */
export const local2world = (p: V3, pos: V3, rot: V3 = [0, 0, 0], scale = 1): V3 => {
  const v = new THREE.Vector3(...p).multiplyScalar(scale).applyEuler(new THREE.Euler(...rot)).add(new THREE.Vector3(...pos));
  return [v.x, v.y, v.z];
};

// ------------------------------------------------------------------ environments
const gradTex = (stops: string[], spot?: string) =>
  once("grad" + stops.join() + spot, () => {
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 512;
    const g = c.getContext("2d")!;
    const gr = g.createLinearGradient(0, 0, 0, 512);
    stops.forEach((s, i) => gr.addColorStop(i / (stops.length - 1), s));
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 512);
    if (spot) {
      const r = g.createRadialGradient(256, 230, 10, 256, 230, 260);
      r.addColorStop(0, spot);
      r.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = r;
      g.fillRect(0, 0, 512, 512);
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });
/** huge gradient sphere: per-scene colour environment (top → bottom of frame) */
export const Backdrop: React.FC<{ stops: string[]; spot?: string; radius?: number; center?: V3; rotY?: number }> = ({ stops, spot, radius = 900, center = [0, 0, 0], rotY = 0 }) => (
  <mesh position={center} rotation={[0, rotY, 0]}>
    <sphereGeometry args={[radius, 48, 24]} />
    <meshBasicMaterial map={gradTex(stops, spot)} side={THREE.BackSide} toneMapped={false} depthWrite={false} />
  </mesh>
);

/** blueprint ground: navy with fine electric-blue grid */
export const gridTex = (major = "#2f6bff", bg = "#0a1730") =>
  once("grid" + major + bg, () => {
    const c = document.createElement("canvas");
    c.width = c.height = 1024;
    const g = c.getContext("2d")!;
    g.fillStyle = bg;
    g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i <= 1024; i += 32) {
      g.strokeStyle = i % 256 === 0 ? major : "rgba(80,140,255,0.16)";
      g.globalAlpha = i % 256 === 0 ? 0.55 : 1;
      g.lineWidth = i % 256 === 0 ? 3 : 1.5;
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke();
      g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke();
    }
    g.globalAlpha = 1;
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = 8;
    return t;
  });
export const GridFloor: React.FC<{ size?: number; repeat?: number; y?: number; opacity?: number }> = ({ size = 400, repeat = 6, y = 0, opacity = 1 }) => {
  const t = gridTex();
  t.repeat.set(repeat, repeat);
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, y, 0]} receiveShadow>
      <planeGeometry args={[size, size]} />
      <meshStandardMaterial map={t} roughness={0.55} metalness={0.2} transparent={opacity < 1} opacity={opacity} />
    </mesh>
  );
};

// ------------------------------------------------------------------ exploded card
const roundedPts = (w: number, h: number, r: number, n = 10): THREE.Vector3[] => {
  const pts: THREE.Vector3[] = [];
  const corners: [number, number, number][] = [
    [w / 2 - r, h / 2 - r, 0],
    [-w / 2 + r, h / 2 - r, Math.PI / 2],
    [-w / 2 + r, -h / 2 + r, Math.PI],
    [w / 2 - r, -h / 2 + r, (3 * Math.PI) / 2],
  ];
  for (const [cx, cy, a0] of corners) for (let i = 0; i <= n; i++) {
    const a = a0 + (i / n) * (Math.PI / 2);
    pts.push(new THREE.Vector3(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 0));
  }
  return pts;
};
const slabGeo = (th: number) =>
  once("slab" + th, () => {
    const s = new THREE.Shape(roundedPts(CARD.w, CARD.h, CARD.r).map((p) => new THREE.Vector2(p.x, p.y)));
    const g = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: false, curveSegments: 10 });
    // planar UVs over the card
    const uv = g.attributes.uv as THREE.BufferAttribute;
    const pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / CARD.w + 0.5, pos.getY(i) / CARD.h + 0.5);
    return g.translate(0, 0, -th / 2);
  });
const coilGeo = () =>
  once("coil", () => {
    const geos: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 4; i++) {
      const inset = 0.32 + i * 0.11;
      const pts = roundedPts(CARD.w - inset * 2, CARD.h - inset * 2, Math.max(0.15, CARD.r - inset * 0.3), 6);
      geos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true, "catmullrom", 0.05), 260, 0.018, 5, true));
    }
    // leads from the coil to the chip module
    const lead = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-CARD.w / 2 + 0.32, CHIP_POS[1] - 0.2, 0),
      new THREE.Vector3(CHIP_POS[0] - 0.7, CHIP_POS[1] - 0.2, 0),
      new THREE.Vector3(CHIP_POS[0] - 0.3, CHIP_POS[1], 0),
    ]);
    geos.push(new THREE.TubeGeometry(lead, 30, 0.02, 5, false));
    return geos;
  });

export type ExplodeProps = {
  k?: number; // 0 assembled … 1 fully exploded
  xray?: number; // front/back overlays go glassy
  stripeOut?: number; // stripe layer drops out of the card (cm, negative = down)
  stripeHot?: number; // stripe warm glow
  coilGlow?: number;
  chipOff?: number; // chip goes dark (unused)
  dieGlow?: number;
  showStripe?: boolean;
} & React.JSX.IntrinsicElements["group"];
/** physically layered card: front overlay, PVC core with antenna coil, back overlay, stripe, chip module */
export const ExplodedCard: React.FC<ExplodeProps> = ({ k = 0, xray = 0, stripeOut = 0, stripeHot = 0, coilGlow = 0, chipOff = 0, dieGlow = 0, showStripe = true, ...p }) => {
  const gap = 1.35 * k;
  const m = useMemo(() => {
    const front = new THREE.MeshPhysicalMaterial({ map: cardFrontTex("navy"), bumpMap: cardFrontTex("navy"), bumpScale: 1.2, color: "#b4bed4", roughness: 0.55, clearcoat: 0.35, clearcoatRoughness: 0.25, envMapIntensity: 0.4, transparent: true });
    const back = new THREE.MeshPhysicalMaterial({ map: cardBackTex(), color: "#b4bed4", roughness: 0.6, clearcoat: 0.12, envMapIntensity: 0.3, transparent: true });
    const core = new THREE.MeshPhysicalMaterial({ color: "#e9edf2", roughness: 0.35, transmission: 0, transparent: true, opacity: 0.92 });
    const copper = new THREE.MeshStandardMaterial({ color: "#c9733b", metalness: 1, roughness: 0.3, emissive: new THREE.Color("#ff8a3d") });
    const bars = (() => {
      const c = document.createElement("canvas");
      c.width = 1024;
      c.height = 64;
      const g = c.getContext("2d")!;
      g.fillStyle = "#000";
      g.fillRect(0, 0, 1024, 64);
      let sd = 3;
      for (let row = 0; row < 3; row++)
        for (let x = 4; x < 1020; x += 6) {
          sd = (sd * 16807) % 2147483647;
          g.fillStyle = sd % 3 ? "#ff8a3d" : "#ffd2a6";
          g.fillRect(x, 6 + row * 18, sd % 2 ? 2 : 3, 14);
        }
      const t = new THREE.CanvasTexture(c);
      t.colorSpace = THREE.SRGBColorSpace;
      return t;
    })();
    const stripe = new THREE.MeshPhysicalMaterial({ color: "#151210", roughness: 0.25, clearcoat: 0.8, emissive: new THREE.Color("#ff7a2e"), emissiveMap: bars });
    const chip = new THREE.MeshPhysicalMaterial({ map: chipTex(), metalness: 1, roughness: 0.28 });
    const die = new THREE.MeshStandardMaterial({ map: dieTex(), emissiveMap: dieTex(), emissive: new THREE.Color("#ffffff"), roughness: 0.3 });
    const edge = new THREE.MeshStandardMaterial({ color: "#22355c", roughness: 0.35, metalness: 0.3, transparent: true });
    return { front, back, core, copper, stripe, chip, die, edge };
  }, []);
  m.front.opacity = 1 - 0.82 * xray;
  m.back.opacity = 1 - 0.82 * xray;
  m.edge.opacity = 1 - 0.82 * xray;
  m.copper.emissiveIntensity = 0.05 + 1.6 * coilGlow;
  m.stripe.emissiveIntensity = 1.6 * stripeHot;
  m.chip.color.setScalar(1 - 0.7 * chipOff);
  m.die.emissiveIntensity = (0.12 + 1.4 * dieGlow) * (1 - chipOff);
  const th = 0.02;
  const zF = CARD.t / 2 - th / 2 + gap;
  const zB = -CARD.t / 2 + th / 2 - gap;
  return (
    <group {...p}>
      {/* front overlay (printed) */}
      <mesh geometry={slabGeo(th)} position={[0, 0, zF]} material={[m.front, m.edge]} castShadow />
      {/* PVC core + antenna */}
      <mesh geometry={slabGeo(CARD.t - th * 2)} material={m.core} castShadow />
      {(k > 0.02 || xray > 0.02) && coilGeo().map((g, i) => <mesh key={i} geometry={g} material={m.copper} position={[0, 0, CARD.t / 2 - th + 0.002 + gap * 0.04]} />)}
      {/* back overlay */}
      <mesh geometry={slabGeo(th)} position={[0, 0, zB]} rotation={[0, Math.PI, 0]} material={[m.back, m.edge]} castShadow />
      {/* magnetic stripe layer */}
      {showStripe && (
        <mesh position={[0, STRIPE_Y + stripeOut, zB - th / 2 - 0.006 - gap * 0.55 - Math.abs(stripeOut) * 0.25]} rotation={[0, Math.PI, 0]} material={m.stripe}>
          <boxGeometry args={[CARD.w - 0.02, 1.27, 0.008]} />
        </mesh>
      )}
      {/* chip module: contact plate above, die + bond wires below */}
      <group position={[CHIP_POS[0], CHIP_POS[1], CARD.t / 2]}>
        <mesh position={[0, 0, 0.012 + gap * 1.9]} material={m.chip}>
          <boxGeometry args={[1.16, 0.95, 0.02]} />
        </mesh>
        <mesh position={[0, 0, 0.004 + gap * 1.05]} material={m.die}>
          <boxGeometry args={[0.62, 0.56, 0.03]} />
        </mesh>
        <mesh position={[0, 0, gap * 0.6]}>
          <boxGeometry args={[1.12, 0.92, 0.015]} />
          <meshStandardMaterial color="#2d3d24" roughness={0.6} transparent opacity={k > 0.02 ? 0.95 : 0} />
        </mesh>
      </group>
    </group>
  );
};

// ------------------------------------------------------------------ magnetic domains (3 tracks of N/S bits)
export const MagDomains: React.FC<{ head: number; t: number; tracks?: number } & React.JSX.IntrinsicElements["group"]> = ({ head, t, tracks = 3, ...p }) => {
  const per = 120;
  const ref = useRef<THREE.InstancedMesh>(null);
  const bits = useMemo(() => {
    const R = rng(99);
    return Array.from({ length: tracks * per }, () => (R() > 0.5 ? 1 : 0));
  }, [tracks]);
  const geo = useMemo(() => new THREE.BoxGeometry(0.05, 0.3, 0.03), []);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ roughness: 0.4, metalness: 0.3, toneMapped: false }), []);
  useLayoutEffect(() => {
    const im = ref.current!;
    const m4 = new THREE.Matrix4();
    const col = new THREE.Color();
    const pitch = (CARD.w - 0.4) / per;
    for (let tr = 0; tr < tracks; tr++)
      for (let i = 0; i < per; i++) {
        const idx = tr * per + i;
        const x = -CARD.w / 2 + 0.2 + i * pitch;
        const near = Math.exp(-Math.pow((x - head) / 0.45, 2));
        const grow = clamp01(t * 1.5 - (i / per) * 0.5);
        m4.makeScale(1, 0.2 + 0.8 * grow, 1 + 3 * near);
        m4.setPosition(x, (1 - tr) * 0.38, 0.02 + 0.03 * near);
        im.setMatrixAt(idx, m4);
        col.set(bits[idx] ? "#ff5a2e" : "#2f7bff").multiplyScalar(0.35 + 0.65 * grow + 1.4 * near);
        im.setColorAt(idx, col);
      }
    im.instanceMatrix.needsUpdate = true;
    if (im.instanceColor) im.instanceColor.needsUpdate = true;
  });
  return (
    <group {...p}>
      <instancedMesh ref={ref} args={[geo, mat, tracks * per]} />
    </group>
  );
};

// ------------------------------------------------------------------ data paths + packets
export const curveOf = (pts: V3[]) => new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q)), false, "catmullrom", 0.3);
/** glowing path that draws itself from 0..draw */
export const DataPath: React.FC<{ pts: V3[]; draw: number; color?: string; radius?: number; opacity?: number }> = ({ pts, draw, color = CYAN, radius = 0.25, opacity = 0.9 }) => {
  const key = JSON.stringify(pts) + radius;
  const geo = useMemo(() => new THREE.TubeGeometry(curveOf(pts), 160, radius, 8, false), [key]); // eslint-disable-line react-hooks/exhaustive-deps
  const idx = geo.index!.count;
  geo.setDrawRange(0, Math.floor((idx * clamp01(draw)) / 6) * 6);
  if (draw <= 0.001) return null;
  return (
    <mesh geometry={geo}>
      <meshBasicMaterial color={color} toneMapped={false} transparent opacity={opacity} />
    </mesh>
  );
};
/** a glowing data capsule at u ∈ [0,1] along pts */
export const Packet: React.FC<{ pts: V3[]; u: number; color?: string; size?: number }> = ({ pts, u, color = "#ffb04a", size = 1 }) => {
  if (u <= 0 || u >= 1) return null;
  const c = curveOf(pts);
  const p = c.getPointAt(u);
  const tan = c.getTangentAt(u);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), tan);
  return (
    <group position={p} quaternion={q} scale={size}>
      <mesh>
        <capsuleGeometry args={[0.6, 1.8, 4, 12]} />
        <meshBasicMaterial color={color} toneMapped={false} />
      </mesh>
      <mesh rotation={[0, 0, Math.PI / 2]}>
        <capsuleGeometry args={[1.1, 2.2, 4, 12]} />
        <meshBasicMaterial color={color} toneMapped={false} transparent opacity={0.25} depthWrite={false} />
      </mesh>
    </group>
  );
};
export const packetAt = (pts: V3[], u: number): V3 => {
  const p = curveOf(pts).getPointAt(clamp01(u));
  return [p.x, p.y, p.z];
};
/** continuous stream of small particles along a path */
export const Stream: React.FC<{ pts: V3[]; flow: number; on: number; color?: string; n?: number; size?: number }> = ({ pts, flow, on, color = "#ff7a2e", n = 26, size = 0.12 }) => {
  const curve = useMemo(() => curveOf(pts), [JSON.stringify(pts)]); // eslint-disable-line react-hooks/exhaustive-deps
  if (on <= 0.01) return null;
  return (
    <group>
      {Array.from({ length: n }).map((_, i) => {
        const u = (i / n + flow) % 1;
        const p = curve.getPointAt(u);
        const s = size * (0.6 + 0.4 * Math.sin(i * 1.7)) * on;
        return (
          <mesh key={i} position={p}>
            <boxGeometry args={[s * 2.2, s, s]} />
            <meshBasicMaterial color={color} toneMapped={false} />
          </mesh>
        );
      })}
    </group>
  );
};

// ------------------------------------------------------------------ payment-network map pieces
export const BankBuilding: React.FC<{ color?: string; glow?: number } & React.JSX.IntrinsicElements["group"]> = ({ color = "#c9d3e6", glow = 0, ...p }) => (
  <group {...p}>
    <mesh position={[0, 1, 0]} castShadow receiveShadow>
      <boxGeometry args={[26, 2, 16]} />
      <meshStandardMaterial color={color} roughness={0.5} metalness={0.2} />
    </mesh>
    {[-9, -3, 3, 9].map((x) => (
      <mesh key={x} position={[x, 8, 4]} castShadow>
        <cylinderGeometry args={[1.2, 1.3, 12, 16]} />
        <meshStandardMaterial color={color} roughness={0.45} metalness={0.25} />
      </mesh>
    ))}
    <mesh position={[0, 8, -2]} castShadow>
      <boxGeometry args={[22, 12, 8]} />
      <meshStandardMaterial color="#8ea0c2" roughness={0.5} emissive="#4fd8ea" emissiveIntensity={glow * 0.6} />
    </mesh>
    <mesh position={[0, 15, 0]} castShadow>
      <boxGeometry args={[27, 2, 17]} />
      <meshStandardMaterial color={color} roughness={0.5} metalness={0.2} />
    </mesh>
    <mesh position={[0, 18.5, 0]} rotation={[0, 0, 0]} castShadow>
      <cylinderGeometry args={[0.01, 15, 5, 4, 1]} />
      <meshStandardMaterial color={color} roughness={0.5} metalness={0.2} />
    </mesh>
  </group>
);
/** neutral network hub (no network branding): rotating rings + core */
export const Hub: React.FC<{ spin: number; glow?: number } & React.JSX.IntrinsicElements["group"]> = ({ spin, glow = 0.5, ...p }) => (
  <group {...p}>
    <mesh position={[0, 9, 0]}>
      <sphereGeometry args={[4, 32, 16]} />
      <meshStandardMaterial color="#1b3b8a" emissive="#2f7bff" emissiveIntensity={0.6 + glow} roughness={0.3} />
    </mesh>
    {[0, 1, 2].map((i) => (
      <mesh key={i} position={[0, 9, 0]} rotation={[Math.PI / 2 + i * 0.6, spin * (i % 2 ? -1 : 1) + i, 0]}>
        <torusGeometry args={[8 + i * 2.6, 0.22, 8, 96]} />
        <meshBasicMaterial color={i === 1 ? "#ffb04a" : "#6fb6ff"} toneMapped={false} />
      </mesh>
    ))}
    <mesh position={[0, 0.5, 0]} receiveShadow>
      <cylinderGeometry args={[12, 13, 1, 48]} />
      <meshStandardMaterial color="#14223f" roughness={0.4} metalness={0.4} />
    </mesh>
  </group>
);

// ------------------------------------------------------------------ petrol forecourt (dusk, Indian, unbranded)
const curbTex = () =>
  once("curb", () => {
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 64;
    const g = c.getContext("2d")!;
    for (let i = 0; i < 8; i++) {
      g.fillStyle = i % 2 ? "#111" : "#f2c018";
      g.fillRect(i * 64, 0, 64, 64);
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = THREE.RepeatWrapping;
    t.repeat.set(4, 1);
    return t;
  });
const concreteTex = () =>
  once("concrete", () => {
    const c = document.createElement("canvas");
    c.width = c.height = 1024;
    const g = c.getContext("2d")!;
    g.fillStyle = "#6d6a66";
    g.fillRect(0, 0, 1024, 1024);
    const R = rng(4);
    for (let i = 0; i < 30000; i++) {
      const v = 80 + R() * 60;
      g.fillStyle = `rgba(${v},${v - 2},${v - 6},0.25)`;
      g.fillRect(R() * 1024, R() * 1024, 2, 2);
    }
    for (let i = 0; i < 18; i++) {
      g.fillStyle = `rgba(20,18,16,${0.025 + R() * 0.04})`;
      g.beginPath();
      g.ellipse(R() * 1024, R() * 1024, 30 + R() * 80, 20 + R() * 50, R() * 3, 0, Math.PI * 2);
      g.fill();
    }
    g.strokeStyle = "rgba(30,30,30,0.5)";
    g.lineWidth = 3;
    for (let i = 0; i <= 1024; i += 256) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke();
      g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke();
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(10, 10);
    return t;
  });
export const cityGlowTex = () =>
  once("cityglow", () => {
    const c = document.createElement("canvas");
    c.width = 2048;
    c.height = 512;
    const g = c.getContext("2d")!;
    const R = rng(77);
    for (let i = 0; i < 260; i++) {
      const x = R() * 2048, y = 240 + R() * 200, r = 4 + R() * 16;
      const col = R() < 0.6 ? "255,170,80" : R() < 0.5 ? "255,230,190" : "120,180,255";
      const gr = g.createRadialGradient(x, y, 0, x, y, r * 2.5);
      gr.addColorStop(0, `rgba(${col},0.9)`);
      gr.addColorStop(1, `rgba(${col},0)`);
      g.fillStyle = gr;
      g.fillRect(x - r * 3, y - r * 3, r * 6, r * 6);
    }
    // low building silhouettes
    g.fillStyle = "rgba(14,18,34,0.85)";
    let x = 0;
    while (x < 2048) {
      const w = 40 + R() * 120, h = 40 + R() * 130;
      g.fillRect(x, 512 - 90 - h, w, h + 90);
      x += w + R() * 20;
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });
/** canopy + islands + dispensers placed by caller; units cm */
export const Forecourt: React.FC<{ children?: React.ReactNode }> = ({ children }) => {
  const curb = curbTex();
  return (
    <group>
      <Backdrop stops={["#0b1736", "#22305e", "#8a4a3a", "#f08a3c", "#2a2420"]} radius={3200} />
      <mesh position={[0, 300, -2600]}>
        <planeGeometry args={[7000, 1200]} />
        <meshBasicMaterial map={cityGlowTex()} transparent toneMapped={false} depthWrite={false} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[6000, 6000]} />
        <meshStandardMaterial map={concreteTex()} roughness={0.62} metalness={0.05} />
      </mesh>
      {/* canopy */}
      <mesh position={[0, 560, -100]} castShadow>
        <boxGeometry args={[1500, 50, 900]} />
        <meshStandardMaterial color="#e9eaec" roughness={0.6} />
      </mesh>
      <mesh position={[0, 588, 352]}>
        <boxGeometry args={[1500, 4, 4]} />
        <meshBasicMaterial color="#ff8a3d" toneMapped={false} />
      </mesh>
      {[-450, -150, 150, 450].map((x) =>
        [-300, 100].map((z) => (
          <mesh key={x + "_" + z} position={[x, 534, z]} rotation={[Math.PI / 2, 0, 0]}>
            <planeGeometry args={[180, 40]} />
            <meshBasicMaterial color="#fff6e6" toneMapped={false} />
          </mesh>
        )),
      )}
      {[-600, 600].map((x) => (
        <mesh key={x} position={[x, 270, -100]} castShadow>
          <boxGeometry args={[40, 540, 40]} />
          <meshStandardMaterial color="#d8d9db" roughness={0.6} />
        </mesh>
      ))}
      {/* islands */}
      {[-190, 190].map((x) => (
        <group key={x} position={[x, 0, -20]}>
          <mesh position={[0, 9, 0]} receiveShadow castShadow>
            <boxGeometry args={[130, 18, 60]} />
            <meshStandardMaterial color="#9a9893" roughness={0.8} />
          </mesh>
          <mesh position={[0, 9, 30.2]}>
            <planeGeometry args={[130, 18]} />
            <meshStandardMaterial map={curb} roughness={0.7} />
          </mesh>
        </group>
      ))}
      <pointLight position={[0, 500, 200]} intensity={60000} distance={1600} decay={2} color="#fff1dc" />
      <pointLight position={[-300, 500, -200]} intensity={40000} distance={1400} decay={2} color="#fff1dc" />
      <pointLight position={[300, 500, -200]} intensity={40000} distance={1400} decay={2} color="#fff1dc" />
      {children}
    </group>
  );
};

// ------------------------------------------------------------------ peeling stripe
/** stripe strip that curls away from the card back from right to left, then breaks into flakes */
export const PeelStripe: React.FC<{ peel: number; dissolve: number } & React.JSX.IntrinsicElements["group"]> = ({ peel, dissolve, ...p }) => {
  const geo = useMemo(() => new THREE.PlaneGeometry(CARD.w - 0.02, 1.27, 120, 2), []);
  const base = useMemo(() => Float32Array.from(geo.attributes.position.array as Float32Array), [geo]);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const w = CARD.w;
  const line = w / 2 - peel * (w + 1.5); // moves right → left
  const r = 0.55;
  for (let i = 0; i < pos.count; i++) {
    const x = base[i * 3], y = base[i * 3 + 1];
    let nx = x, nz = 0;
    if (x > line) {
      const d = x - line;
      const a = Math.min(d / r, Math.PI * 0.85);
      nx = line + r * Math.sin(a) + (d > r * Math.PI * 0.85 ? -(d - r * Math.PI * 0.85) * Math.cos(Math.PI * 0.15) * 0.6 : 0);
      nz = r * (1 - Math.cos(a)) + (d > r * Math.PI * 0.85 ? (d - r * Math.PI * 0.85) * 0.8 : 0);
    }
    pos.setXYZ(i, nx, y, nz);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  const flakes = useMemo(() => {
    const R = rng(13);
    return Array.from({ length: 70 }, () => ({ x: (R() - 0.5) * w, y: (R() - 0.5) * 1.2, vx: (R() - 0.3) * 4, vy: 1 + R() * 3, vz: 1 + R() * 4, r: R() * 6 }));
  }, [w]);
  return (
    <group {...p}>
      {dissolve < 0.98 && (
        <mesh geometry={geo}>
          <meshPhysicalMaterial color="#141210" roughness={0.25} clearcoat={0.8} side={THREE.DoubleSide} transparent opacity={1 - dissolve} emissive="#ff6a1f" emissiveIntensity={0.25 * peel} />
        </mesh>
      )}
      {dissolve > 0.01 &&
        flakes.map((fl, i) => (
          <mesh key={i} position={[fl.x + fl.vx * dissolve, fl.y + fl.vy * dissolve, 1.5 + fl.vz * dissolve]} rotation={[fl.r * dissolve, fl.r, 0]}>
            <boxGeometry args={[0.18, 0.18, 0.01]} />
            <meshBasicMaterial color={i % 3 ? "#ff7a2e" : "#2a2422"} toneMapped={false} transparent opacity={1 - dissolve} />
          </mesh>
        ))}
    </group>
  );
};
