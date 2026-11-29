/**
 * Lightweight CSS-3D toolkit: a perspective camera, extruded letters, boxes,
 * floors and atmosphere. Everything renders in plain Chromium (no WebGL).
 *
 * Rules that keep preserve-3d intact: never put opacity/filter on a node that
 * has 3D children — apply them to leaves only.
 */
import React from "react";
import { Easing, interpolate, random } from "remotion";
import { DISPLAY } from "../sms/theme";

export type Cam = { x?: number; y?: number; dolly?: number; rx?: number; ry?: number; rz?: number };
export const PERSP = 1400;

export const ease = Easing.bezier(0.45, 0, 0.2, 1); // cinematic in-out
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);

/** Interpolate a value over keyframes [[frame, value], ...] with cinematic easing. */
export const kf = (f: number, keys: [number, number][], e = ease) => {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i][0]) {
      return interpolate(f, [keys[i - 1][0], keys[i][0]], [keys[i - 1][1], keys[i][1]], { easing: e });
    }
  }
  return keys[keys.length - 1][1];
};

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const prog = (f: number, a: number, b: number, e = ease) => (f <= a ? 0 : f >= b ? 1 : e((f - a) / (b - a)));

const camTransform = (c: Cam) =>
  `translateZ(${c.dolly ?? 0}px) rotateZ(${c.rz ?? 0}deg) rotateX(${c.rx ?? 0}deg) rotateY(${c.ry ?? 0}deg) translate3d(${-(c.x ?? 0)}px, ${-(c.y ?? 0)}px, 0px)`;

/** Project a world point to screen pixels (matches the CSS transform above). */
export const project = (p: [number, number, number], c: Cam, persp = PERSP) => {
  let [x, y, z] = [p[0] - (c.x ?? 0), p[1] - (c.y ?? 0), p[2]];
  const ry = ((c.ry ?? 0) * Math.PI) / 180;
  [x, z] = [x * Math.cos(ry) + z * Math.sin(ry), -x * Math.sin(ry) + z * Math.cos(ry)];
  const rx = ((c.rx ?? 0) * Math.PI) / 180;
  [y, z] = [y * Math.cos(rx) - z * Math.sin(rx), y * Math.sin(rx) + z * Math.cos(rx)];
  const rz = ((c.rz ?? 0) * Math.PI) / 180;
  [x, y] = [x * Math.cos(rz) - y * Math.sin(rz), x * Math.sin(rz) + y * Math.cos(rz)];
  z += c.dolly ?? 0;
  const k = persp / (persp - z);
  return { x: 540 + x * k, y: 960 + y * k, k };
};

export const Stage: React.FC<{ cam: Cam; children: React.ReactNode; persp?: number; bg?: string }> = ({ cam, children, persp = PERSP, bg }) => (
  <div style={{ position: "absolute", inset: 0, perspective: persp, perspectiveOrigin: "50% 50%", overflow: "hidden", background: bg }}>
    <div style={{ position: "absolute", left: 540, top: 960, width: 0, height: 0, transformStyle: "preserve-3d", transform: camTransform(cam) }}>
      {children}
    </div>
  </div>
);

/** Positions children (centred) in world space. */
export const Obj: React.FC<{
  x?: number;
  y?: number;
  z?: number;
  rx?: number;
  ry?: number;
  rz?: number;
  s?: number;
  children: React.ReactNode;
}> = ({ x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1, children }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      width: 0,
      height: 0,
      transformStyle: "preserve-3d",
      transform: `translate3d(${x}px, ${y}px, ${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${s})`,
    }}
  >
    {children}
  </div>
);

/** Centred flat element (leaf). */
export const Flat: React.FC<{ w: number; h: number; style?: React.CSSProperties; children?: React.ReactNode }> = ({ w, h, style, children }) => (
  <div style={{ position: "absolute", left: -w / 2, top: -h / 2, width: w, height: h, ...style }}>{children}</div>
);

export type Finish = "metal" | "stone" | "neon" | "acrylic" | "glass";

const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const c = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return `rgb(${c((n >> 16) & 255)},${c((n >> 8) & 255)},${c(n & 255)})`;
};

/** Extruded 3D letter built from stacked glyph layers. */
export const Letter3D: React.FC<{
  ch: string;
  size: number;
  color: string;
  finish?: Finish;
  depth?: number;
  layers?: number;
  glow?: number; // 0..1 emission
  on?: number; // neon power 0..1
}> = ({ ch, size, color, finish = "metal", depth, layers = 14, glow = 0.5, on = 1 }) => {
  const d = depth ?? size * 0.22;
  const glyph: React.CSSProperties = {
    position: "absolute",
    left: 0,
    top: 0,
    transform: "translate(-50%, -50%)",
    fontFamily: DISPLAY,
    fontWeight: 900,
    fontSize: size,
    lineHeight: 1,
    whiteSpace: "nowrap",
  };
  const face: Record<Finish, React.CSSProperties> = {
    metal: {
      backgroundImage: `linear-gradient(170deg, #FFFFFF 0%, ${shade(color, 1.25)} 22%, ${shade(color, 0.55)} 48%, ${shade(color, 1.1)} 62%, ${shade(color, 0.35)} 100%)`,
      WebkitBackgroundClip: "text",
      color: "transparent",
      textShadow: `0 0 ${20 + 60 * glow}px ${color}${Math.round(80 + 150 * glow).toString(16)}`,
    },
    stone: {
      backgroundImage: `linear-gradient(175deg, #F4F6FA 0%, #C9CED8 35%, #8E95A3 70%, #5E6472 100%)`,
      WebkitBackgroundClip: "text",
      color: "transparent",
      textShadow: `0 0 ${10 + 50 * glow}px ${color}`,
    },
    acrylic: {
      color: `${color}CC`,
      textShadow: `0 0 ${18 + 50 * glow}px ${color}`,
    },
    glass: {
      color: "rgba(255,255,255,0.18)",
      WebkitTextStroke: `2px ${color}`,
      textShadow: `0 0 ${20 + 40 * glow}px ${color}`,
    },
    neon: {
      color: on > 0.5 ? "#FFF3E6" : "rgba(255,255,255,0.08)",
      WebkitTextStroke: `${Math.max(2, size * 0.02)}px ${on > 0.5 ? color : shade(color, 0.4)}`,
      textShadow: on > 0.5 ? `0 0 8px ${color}, 0 0 30px ${color}, 0 0 80px ${color}, 0 0 140px ${color}` : "none",
    },
  };
  const side = (i: number) => {
    const t = i / layers;
    if (finish === "neon") return "rgba(40,20,10,0.9)";
    if (finish === "stone") return shade("#9AA1AE", 0.85 - 0.45 * t);
    if (finish === "acrylic" || finish === "glass") return `${color}${Math.round(110 - 70 * t).toString(16).padStart(2, "0")}`;
    return shade(color, 0.55 - 0.4 * t);
  };
  const ls = finish === "neon" ? 4 : layers;
  return (
    <div style={{ position: "absolute", transformStyle: "preserve-3d" }}>
      {new Array(ls).fill(0).map((_, k) => {
        const i = ls - k; // back to front
        return (
          <div key={i} style={{ ...glyph, color: side(i), transform: `translate(-50%, -50%) translateZ(${(-i * d) / ls}px)` }}>
            {ch}
          </div>
        );
      })}
      <div style={{ ...glyph, ...face[finish] }}>{ch}</div>
    </div>
  );
};

/** Axis-aligned 3D box, centred on its origin. */
export const Box3D: React.FC<{
  w: number;
  h: number;
  d: number;
  faces: { front: string; side: string; top: string; back?: string; bottom?: string };
  radius?: number;
  front?: React.ReactNode;
  frontStyle?: React.CSSProperties;
}> = ({ w, h, d, faces, radius = 0, front, frontStyle }) => {
  const f = (W: number, H: number, bg: string, tr: string, extra?: React.CSSProperties, kids?: React.ReactNode) => (
    <div style={{ position: "absolute", left: -W / 2, top: -H / 2, width: W, height: H, background: bg, transform: tr, borderRadius: radius, backfaceVisibility: "hidden", ...extra }}>
      {kids}
    </div>
  );
  return (
    <div style={{ position: "absolute", transformStyle: "preserve-3d" }}>
      {f(w, h, faces.back ?? faces.side, `rotateY(180deg) translateZ(${d / 2}px)`)}
      {f(d, h, faces.side, `rotateY(-90deg) translateZ(${w / 2}px)`, { borderRadius: 0 })}
      {f(d, h, faces.side, `rotateY(90deg) translateZ(${w / 2}px)`, { borderRadius: 0 })}
      {f(w, d, faces.top, `rotateX(90deg) translateZ(${h / 2}px)`, { borderRadius: 0 })}
      {f(w, d, faces.bottom ?? faces.side, `rotateX(-90deg) translateZ(${h / 2}px)`, { borderRadius: 0 })}
      {f(w, h, faces.front, `translateZ(${d / 2}px)`, frontStyle, front)}
    </div>
  );
};

/** Horizontal floor plane at height y (world). */
export const Floor: React.FC<{ y: number; size?: number; bg: string; z?: number }> = ({ y, size = 4000, bg, z = 0 }) => (
  <div
    style={{
      position: "absolute",
      left: -size / 2,
      top: -size / 2,
      width: size,
      height: size,
      background: bg,
      transform: `translate3d(0px, ${y}px, ${z}px) rotateX(90deg)`,
    }}
  />
);

/** Soft depth-of-field particles. Leaves only. */
export const Dust: React.FC<{ f: number; n?: number; color?: string; spread?: [number, number, number]; focusZ?: number; seed?: string; speed?: number; size?: number }> = ({
  f,
  n = 40,
  color = "#FFE9C7",
  spread = [1400, 2200, 1200],
  focusZ = 0,
  seed = "d",
  speed = 1,
  size = 5,
}) => (
  <>
    {new Array(n).fill(0).map((_, i) => {
      const x = (random(`${seed}x${i}`) - 0.5) * spread[0] + Math.sin(f / 40 + i) * 12;
      const y = (((random(`${seed}y${i}`) * spread[1] - f * speed * (0.3 + random(`${seed}v${i}`))) % spread[1]) + spread[1]) % spread[1] - spread[1] / 2;
      const z = (random(`${seed}z${i}`) - 0.5) * spread[2];
      const r = size * (0.5 + random(`${seed}r${i}`));
      const blur = Math.min(14, Math.abs(z - focusZ) / 45);
      return (
        <Obj key={i} x={x} y={y} z={z}>
          <div
            style={{
              position: "absolute",
              left: -r - blur,
              top: -r - blur,
              width: 2 * (r + blur),
              height: 2 * (r + blur),
              borderRadius: "50%",
              background: `radial-gradient(circle, ${color} 0%, ${color}00 ${blur > 4 ? 70 : 60}%)`,
              opacity: (0.35 + 0.5 * random(`${seed}o${i}`)) * (blur > 6 ? 0.6 : 1),
            }}
          />
        </Obj>
      );
    })}
  </>
);

/** Volumetric light shaft (screen blend). */
export const Shaft: React.FC<{ w: number; h: number; color: string; angle?: number; opacity?: number }> = ({ w, h, color, angle = 0, opacity = 0.5 }) => (
  <div
    style={{
      position: "absolute",
      left: -w / 2,
      top: -h / 2,
      width: w,
      height: h,
      transform: `rotate(${angle}deg)`,
      background: `linear-gradient(180deg, ${color} 0%, ${color}55 40%, ${color}00 100%)`,
      filter: "blur(18px)",
      opacity,
      mixBlendMode: "screen",
      clipPath: "polygon(35% 0, 65% 0, 100% 100%, 0 100%)",
    }}
  />
);

/** Anamorphic streak flare in screen space. */
export const Flare: React.FC<{ x: number; y: number; color: string; a: number; w?: number }> = ({ x, y, color, a, w = 900 }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, pointerEvents: "none", mixBlendMode: "screen", opacity: a }}>
    <div style={{ position: "absolute", left: x - w / 2, top: y - 3, width: w, height: 6, background: `linear-gradient(90deg, transparent, ${color}, white, ${color}, transparent)`, filter: "blur(2px)" }} />
    <div style={{ position: "absolute", left: x - 90, top: y - 90, width: 180, height: 180, borderRadius: "50%", background: `radial-gradient(circle, white 0%, ${color} 18%, transparent 65%)` }} />
    <div style={{ position: "absolute", left: x - w * 0.3 - 30, top: y - 30, width: 60, height: 60, borderRadius: "50%", border: `2px solid ${color}55` }} />
  </div>
);

/** Screen-space camera shake for impacts. */
export const shake = (f: number, at: number, amp = 14, dur = 10) => {
  const t = f - at;
  if (t < 0 || t > dur) return { x: 0, y: 0, r: 0 };
  const k = amp * (1 - t / dur);
  return { x: (random(`sx${f}`) - 0.5) * 2 * k, y: (random(`sy${f}`) - 0.5) * 2 * k, r: (random(`sr${f}`) - 0.5) * k * 0.08 };
};
