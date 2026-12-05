// Procedural textures + shared materials. Everything is generated on canvas
// with a seeded PRNG so every rendered frame is identical across workers.
import * as THREE from "three";
import { drawBrandLogo } from "./brand";

export const IR_RED = "#8f1912"; // deep railway red
export const IR_RED_DARK = "#5e0f0b";
export const CREAM = "#f4ecd8";

export const rng = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const cache = new Map<string, unknown>();
const once = <T,>(key: string, make: () => T): T => {
  if (!cache.has(key)) cache.set(key, make());
  return cache.get(key) as T;
};

const canvas = (w: number, h: number) => {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return [c, c.getContext("2d")!] as const;
};
const toTex = (c: HTMLCanvasElement, repeat?: [number, number], srgb = true) => {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(...repeat);
  }
  return t;
};

const FONT_HI = "'Mukta', 'Noto Sans Devanagari', sans-serif";
const FONT_EN = "'Oswald', 'Barlow Condensed', sans-serif";
const FONT_BRAND = "'Inter', sans-serif";

// ---------------- coach side livery ----------------
// canvas covers the body side from floor (y=1.30) to cant rail (y=3.75), 21.2 m long
export const coachSideTex = (num: string) =>
  once("coach" + num, () => {
    const W = 4096, H = 474; // 193 px per metre
    const m = W / 21.2;
    const [c, g] = canvas(W, H);
    const R = rng(num.length * 977 + num.charCodeAt(num.length - 1));
    // body paint with subtle vertical shading
    const grad = g.createLinearGradient(0, 0, 0, H);
    grad.addColorStop(0, "#a3231a");
    grad.addColorStop(0.55, IR_RED);
    grad.addColorStop(1, "#6d130d");
    g.fillStyle = grad;
    g.fillRect(0, 0, W, H);
    // panel seams + rivet lines
    g.strokeStyle = "rgba(0,0,0,0.28)";
    g.lineWidth = 2;
    for (let x = 0.9; x < 21; x += 1.32) {
      g.beginPath();
      g.moveTo(x * m, 0);
      g.lineTo(x * m, H);
      g.stroke();
    }
    g.fillStyle = "rgba(0,0,0,0.25)";
    for (let x = 6; x < W; x += 22) {
      g.fillRect(x, H - 18, 3, 3);
      g.fillRect(x, 18, 3, 3);
    }
    // doors at both ends
    const door = (x0: number) => {
      g.strokeStyle = "rgba(20,0,0,0.75)";
      g.lineWidth = 5;
      g.strokeRect(x0 * m, 30, 0.78 * m, H - 34);
      win(x0 + 0.17, 0.44, 0.44, 0.62, false);
      g.fillStyle = "#c9c9c9";
      g.fillRect((x0 + 0.62) * m, H * 0.62, 8, 40);
    };
    // windows (barred, aluminium framed, like Indian sleeper coaches)
    const win = (x0: number, y0: number, w: number, h: number, bars = true) => {
      const X = x0 * m, Y = y0 * m, Wd = w * m, Hd = h * m;
      g.fillStyle = "#b9bcc0";
      g.fillRect(X - 9, Y - 9, Wd + 18, Hd + 18);
      g.fillStyle = "#6f7378";
      g.fillRect(X - 3, Y - 3, Wd + 6, Hd + 6);
      const gl = g.createLinearGradient(X, Y, X + Wd, Y + Hd);
      gl.addColorStop(0, "#1d2a33");
      gl.addColorStop(0.45, "#33495a");
      gl.addColorStop(0.5, "#6b8496");
      gl.addColorStop(0.56, "#2a3b47");
      gl.addColorStop(1, "#0d1418");
      g.fillStyle = gl;
      g.fillRect(X, Y, Wd, Hd);
      // faint interior silhouettes
      g.fillStyle = "rgba(0,0,0,0.35)";
      g.fillRect(X, Y + Hd * 0.55, Wd, Hd * 0.45);
      if (bars) {
        g.fillStyle = "#d8dadc";
        for (let i = 1; i < 6; i++) g.fillRect(X, Y + (Hd * i) / 6 - 3, Wd, 6);
        g.fillStyle = "#9ea2a6";
        g.fillRect(X + Wd / 2 - 3, Y, 6, Hd);
      }
    };
    // livery bands (matching the user's reference train)
    g.fillStyle = "#e2b42a";
    g.fillRect(0, 1.7 * m, W, 0.16 * m);
    g.fillStyle = CREAM;
    g.fillRect(0, 1.93 * m, W, 0.035 * m);
    g.fillStyle = "#7d8288";
    g.fillRect(0, 2.27 * m, W, H - 2.27 * m);
    g.fillStyle = "rgba(0,0,0,0.25)";
    g.fillRect(0, 2.27 * m, W, 4);
    door(0.12);
    door(21.2 - 0.9);
    for (let i = 0; i < 9; i++) win(1.75 + i * 1.98, 0.62, 1.2, 0.92);
    // lettering (above the windows) + number (below the band)
    g.textBaseline = "middle";
    g.fillStyle = CREAM;
    g.textAlign = "center";
    g.font = `700 60px ${FONT_HI}`;
    g.fillText("भारतीय रेल", W * 0.5 - 330, 0.33 * m);
    g.font = `600 54px ${FONT_EN}`;
    g.fillText("INDIAN RAILWAYS", W * 0.5 + 250, 0.33 * m);
    g.font = `600 40px ${FONT_EN}`;
    g.textAlign = "left";
    g.fillText(num, 1.3 * m, 2.1 * m);
    g.textAlign = "right";
    g.fillText("SL", W - 1.3 * m, 0.33 * m);
    g.font = `500 26px ${FONT_EN}`;
    g.fillText("NR  •  ICF", W - 1.3 * m, 2.1 * m);
    // JUST KNOW IT livery badge (fan-made livery) on the upper panel
    drawBrandLogo(g, 1.15 * m, 0.08 * m, 0.46 * m, FONT_BRAND);
    // grime / dust towards the bottom edge + streaks
    const dirt = g.createLinearGradient(0, H * 0.7, 0, H);
    dirt.addColorStop(0, "rgba(40,25,15,0)");
    dirt.addColorStop(1, "rgba(40,25,15,0.45)");
    g.fillStyle = dirt;
    g.fillRect(0, 0, W, H);
    for (let i = 0; i < 160; i++) {
      g.fillStyle = `rgba(30,15,10,${0.04 + R() * 0.06})`;
      g.fillRect(R() * W, R() * H * 0.4 + H * 0.5, 2 + R() * 4, 20 + R() * 120);
    }
    return toTex(c);
  });

// ---------------- locomotive side ----------------
export const locoSideTex = () =>
  once("loco", () => {
    // 19 m long, covers y 1.30 → 3.90 (2.6 m)
    const W = 4096, H = 560;
    const m = W / 19;
    const [c, g] = canvas(W, H);
    const grad = g.createLinearGradient(0, 0, 0, H);
    grad.addColorStop(0, "#b02a1e");
    grad.addColorStop(0.6, IR_RED);
    grad.addColorStop(1, "#6a120c");
    g.fillStyle = grad;
    g.fillRect(0, 0, W, H);
    // yellow band + cream pinstripe + grey skirt (WAP-7-style)
    g.fillStyle = "#e2b42a";
    g.fillRect(0, 1.72 * m, W, 0.2 * m);
    g.fillStyle = CREAM;
    g.fillRect(0, 1.6 * m, W, 0.045 * m);
    g.fillStyle = "#858a90";
    g.fillRect(0, 2.2 * m, W, H - 2.2 * m);
    g.fillStyle = "rgba(0,0,0,0.3)";
    g.fillRect(0, 2.2 * m, W, 5);
    // cab doors + windows at both ends
    for (const x0 of [0.45, 19 - 1.25]) {
      g.strokeStyle = "rgba(15,0,0,0.8)";
      g.lineWidth = 6;
      g.strokeRect(x0 * m, 0.12 * m, 0.8 * m, 2.05 * m);
      g.fillStyle = "#18232b";
      g.fillRect((x0 + 0.1) * m, 0.25 * m, 0.6 * m, 0.62 * m);
      g.fillStyle = "rgba(150,180,200,0.35)";
      g.fillRect((x0 + 0.1) * m, 0.25 * m, 0.6 * m, 18);
      g.fillStyle = "#c9c9c9";
      g.fillRect((x0 + 0.66) * m, 1.1 * m, 8, 0.3 * m);
    }
    // machine-room side windows + louvred grilles
    for (let i = 0; i < 5; i++) {
      if (i === 2) continue; // brand decal panel
      const X = (2.8 + i * 2.75) * m, Y = 0.22 * m, Wd = 2.0 * m, Hd = 1.05 * m;
      g.fillStyle = "#3a0a07";
      g.fillRect(X - 6, Y - 6, Wd + 12, Hd + 12);
      if (i % 2 === 1) {
        g.fillStyle = "#2a3540";
        g.fillRect(X, Y, Wd, Hd * 0.5);
      }
      for (let y = i % 2 === 1 ? Hd * 0.55 : 0; y < Hd; y += 14) {
        g.fillStyle = "#771510";
        g.fillRect(X, Y + y, Wd, 8);
        g.fillStyle = "#2a0503";
        g.fillRect(X, Y + y + 8, Wd, 6);
      }
    }
    g.fillStyle = CREAM;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = `800 92px ${FONT_HI}`;
    g.fillText("भारतीय रेल", 4.6 * m, 1.42 * m);
    g.font = `600 44px ${FONT_EN}`;
    g.fillText("INDIAN RAILWAYS", 13.6 * m, 1.42 * m);
    g.fillStyle = "#f6f1e4";
    g.font = `600 46px ${FONT_EN}`;
    g.fillText("30451", 9.5 * m, 2.06 * m);
    // JUST KNOW IT decal across the middle machine-room panel, centred
    {
      const h = 0.7 * m;
      g.font = `600 ${h * 0.5}px ${FONT_BRAND}`;
      const probe = drawBrandLogo(document.createElement("canvas").getContext("2d")!, 0, 0, h, FONT_BRAND, { alpha: 0 });
      drawBrandLogo(g, 9.55 * m - probe / 2, 0.4 * m, h, FONT_BRAND);
    }
    const dirt = g.createLinearGradient(0, H * 0.75, 0, H);
    dirt.addColorStop(0, "rgba(30,20,12,0)");
    dirt.addColorStop(1, "rgba(30,20,12,0.5)");
    g.fillStyle = dirt;
    g.fillRect(0, 0, W, H);
    return toTex(c);
  });

/** loco cab front: windscreens, EXPRESS board, yellow chevron, marker lights, number */
export const locoFrontTex = () =>
  once("locoFront", () => {
    // 3.05 m wide × 2.6 m tall (y 1.30 → 3.90)
    const W = 1024, H = 873;
    const m = W / 3.05;
    const [c, g] = canvas(W, H);
    const Y = (y: number) => (3.9 - y) * m; // world height → canvas row
    const grad = g.createLinearGradient(0, 0, 0, H);
    grad.addColorStop(0, "#b52c20");
    grad.addColorStop(1, "#7a150e");
    g.fillStyle = grad;
    g.fillRect(0, 0, W, H);
    // destination board
    g.fillStyle = "#121212";
    g.fillRect(W * 0.3, Y(3.86), W * 0.4, 0.2 * m);
    g.fillStyle = "#ffb52e";
    g.font = `600 52px ${FONT_EN}`;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("EXPRESS", W / 2, Y(3.76));
    // two windscreens with protective grilles
    for (const x of [0.2, 1.6]) {
      const X = x * m, Wd = 1.25 * m, top = Y(3.6), Hd = 0.78 * m;
      g.fillStyle = "#d9d9d9";
      g.fillRect(X - 8, top - 8, Wd + 16, Hd + 16);
      const gl = g.createLinearGradient(X, top, X + Wd, top + Hd);
      gl.addColorStop(0, "#22323d");
      gl.addColorStop(0.5, "#5d7484");
      gl.addColorStop(1, "#101a20");
      g.fillStyle = gl;
      g.fillRect(X, top, Wd, Hd);
      g.fillStyle = "rgba(120,30,25,0.9)";
      for (let i = 1; i < 9; i++) g.fillRect(X + (Wd * i) / 9 - 3, top, 6, Hd);
    }
    // yellow band with the nose chevron
    g.fillStyle = "#e2b42a";
    g.fillRect(0, Y(2.62), W * 0.22, 0.16 * m);
    g.fillRect(W * 0.78, Y(2.62), W * 0.22, 0.16 * m);
    g.beginPath();
    g.moveTo(W * 0.22, Y(2.62));
    g.lineTo(W * 0.5, Y(2.25));
    g.lineTo(W * 0.78, Y(2.62));
    g.lineTo(W * 0.78, Y(2.46));
    g.lineTo(W * 0.5, Y(2.07));
    g.lineTo(W * 0.22, Y(2.46));
    g.closePath();
    g.fill();
    // marker light housings
    for (const x of [0.4, 2.65]) {
      g.fillStyle = "#1a1a1a";
      g.fillRect(x * m - 26, Y(2.95), 52, 0.28 * m);
    }
    g.fillStyle = "#1a1a1a";
    g.fillRect(W / 2 - 70, Y(2.95), 140, 0.16 * m);
    g.fillStyle = CREAM;
    g.font = `600 44px ${FONT_EN}`;
    g.fillText("30451", W * 0.78, Y(2.2));
    // lower grey skirt
    g.fillStyle = "#7d8288";
    g.fillRect(0, Y(1.62), W, H - Y(1.62));
    return toTex(c);
  });

// ---------------- ground textures ----------------
export const ballastTex = () =>
  once("ballast", () => {
    const S = 1024;
    const [c, g] = canvas(S, S);
    const R = rng(7);
    g.fillStyle = "#4b4842";
    g.fillRect(0, 0, S, S);
    for (let i = 0; i < 9000; i++) {
      const x = R() * S, y = R() * S, r = 4 + R() * 9;
      const v = 70 + R() * 90;
      g.fillStyle = `rgba(0,0,0,0.35)`;
      g.beginPath();
      g.ellipse(x + 2, y + 3, r, r * (0.6 + R() * 0.4), R() * 3, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = `rgb(${v + 8},${v + 4},${v - 4})`;
      g.beginPath();
      const n = 5 + Math.floor(R() * 3);
      for (let k = 0; k < n; k++) {
        const a = (k / n) * Math.PI * 2, rr = r * (0.7 + R() * 0.5);
        g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.8);
      }
      g.fill();
      g.fillStyle = "rgba(255,255,255,0.12)";
      g.fillRect(x - r * 0.3, y - r * 0.4, r * 0.5, r * 0.25);
    }
    // wrap edges: draw again offset so the tile is seamless enough
    return toTex(c, [1, 1]);
  });

export const grassTex = () =>
  once("grass", () => {
    const S = 1024;
    const [c, g] = canvas(S, S);
    const R = rng(11);
    g.fillStyle = "#56602f";
    g.fillRect(0, 0, S, S);
    for (let i = 0; i < 400; i++) {
      g.fillStyle = R() < 0.3 ? `rgba(${140 + R() * 40},${120 + R() * 30},${60 + R() * 20},0.16)` : `rgba(${60 + R() * 50},${78 + R() * 45},${28 + R() * 25},0.2)`;
      g.beginPath();
      g.arc(R() * S, R() * S, 20 + R() * 80, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 26000; i++) {
      const x = R() * S, y = R() * S;
      const v = R();
      g.strokeStyle = v < 0.18 ? "rgba(170,148,92,0.6)" : `rgba(${58 + v * 60},${84 + v * 55},${30 + v * 22},0.7)`;
      g.lineWidth = 1.5;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + (R() - 0.5) * 5, y - 5 - R() * 9);
      g.stroke();
    }
    return toTex(c, [1, 1]);
  });

export const concreteTex = () =>
  once("concrete", () => {
    const S = 256;
    const [c, g] = canvas(S, S);
    const R = rng(3);
    g.fillStyle = "#a19d94";
    g.fillRect(0, 0, S, S);
    for (let i = 0; i < 3000; i++) {
      const v = 120 + R() * 70;
      g.fillStyle = `rgba(${v},${v - 3},${v - 8},0.5)`;
      g.fillRect(R() * S, R() * S, 1 + R() * 3, 1 + R() * 3);
    }
    g.fillStyle = "rgba(60,40,25,0.25)";
    g.fillRect(0, S * 0.75, S, S * 0.25);
    return toTex(c);
  });

// ---------------- sky + distant hills ----------------
export const skyTex = () =>
  once("sky", () => {
    const [c, g] = canvas(16, 512);
    const grad = g.createLinearGradient(0, 0, 0, 512);
    // late-afternoon: deep zenith, hazy warm horizon
    grad.addColorStop(0, "#4f7396");
    grad.addColorStop(0.45, "#8fa9bd");
    grad.addColorStop(0.72, "#cfc6b3");
    grad.addColorStop(0.88, "#ead2aa");
    grad.addColorStop(1, "#efd9b3");
    g.fillStyle = grad;
    g.fillRect(0, 0, 16, 512);
    return toTex(c);
  });

export const hillsTex = () =>
  once("hills", () => {
    const W = 4096, H = 640;
    const [c, g] = canvas(W, H);
    const R = rng(21);
    const layer = (base: number, amp: number, col: string, freq: number, trees: string | null) => {
      g.fillStyle = col;
      g.beginPath();
      g.moveTo(0, H);
      const ph = [R() * 6, R() * 6, R() * 6];
      for (let x = 0; x <= W; x += 8) {
        const t = (x / W) * Math.PI * 2;
        const y = base - amp * (0.55 * Math.sin(t * freq + ph[0]) + 0.3 * Math.sin(t * freq * 2.3 + ph[1]) + 0.15 * Math.sin(t * freq * 5.1 + ph[2]));
        g.lineTo(x, y);
        if (trees) {
          // ragged canopy line: small irregular bumps, read as a distant tree line
          g.save();
          g.fillStyle = trees;
          for (let k = 0; k < 4; k++) {
            const r = 1.5 + R() * R() * 5;
            g.beginPath();
            g.ellipse(x + R() * 8, y - r * 0.6 + R() * 2, r * 1.2, r, 0, 0, Math.PI * 2);
            g.fill();
          }
          g.restore();
        }
      }
      g.lineTo(W, H);
      g.closePath();
      g.fill();
    };
    // aerial perspective: far ridges pale and blue, near ones darker and warmer
    layer(330, 150, "rgba(146,160,172,0.55)", 3, null);
    layer(390, 110, "rgba(124,138,136,0.8)", 5, "rgba(116,130,126,0.85)");
    layer(460, 70, "rgba(104,118,92,0.95)", 7, "rgba(96,110,84,1)");
    layer(535, 32, "#5d6a3e", 11, "#4f5c33");
    // haze band sitting on the horizon
    const hz = g.createLinearGradient(0, 420, 0, H);
    hz.addColorStop(0, "rgba(234,214,180,0)");
    hz.addColorStop(0.6, "rgba(234,214,180,0.35)");
    hz.addColorStop(1, "rgba(234,214,180,0.55)");
    g.fillStyle = hz;
    g.fillRect(0, 0, W, H);
    return toTex(c, [1, 1]);
  });

export const hatchTex = () =>
  once("hatch", () => {
    const S = 256;
    const [c, g] = canvas(S, S);
    g.fillStyle = "#8d9196";
    g.fillRect(0, 0, S, S);
    g.strokeStyle = "rgba(40,42,46,0.55)";
    g.lineWidth = 4;
    for (let i = -S; i < S * 2; i += 22) {
      g.beginPath();
      g.moveTo(i, 0);
      g.lineTo(i + S, S);
      g.stroke();
    }
    return toTex(c, [6, 6]);
  });

export const bellowsTex = () =>
  once("bellows", () => {
    const [c, g] = canvas(64, 512);
    for (let y = 0; y < 512; y += 32) {
      const grad = g.createLinearGradient(0, y, 0, y + 32);
      grad.addColorStop(0, "#2b2b2b");
      grad.addColorStop(0.5, "#0d0d0d");
      grad.addColorStop(1, "#262626");
      g.fillStyle = grad;
      g.fillRect(0, y, 64, 32);
    }
    return toTex(c);
  });

/** greyscale roughness variation (scuffs, grime, wear) for weathered metal */
export const metalRoughTex = () =>
  once("metalRough", () => {
    const S = 512;
    const [c, g] = canvas(S, S);
    const R = rng(91);
    g.fillStyle = "rgb(150,150,150)";
    g.fillRect(0, 0, S, S);
    for (let i = 0; i < 700; i++) {
      const v = 90 + R() * 140;
      g.fillStyle = `rgba(${v},${v},${v},0.18)`;
      g.beginPath();
      g.ellipse(R() * S, R() * S, 4 + R() * 40, 2 + R() * 14, R() * 3, 0, Math.PI * 2);
      g.fill();
    }
    // fine directional scratches (polished by contact)
    for (let i = 0; i < 900; i++) {
      const v = R() < 0.5 ? 60 : 210;
      g.strokeStyle = `rgba(${v},${v},${v},0.12)`;
      g.lineWidth = 1;
      const x = R() * S, y = R() * S;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + 10 + R() * 50, y + (R() - 0.5) * 4);
      g.stroke();
    }
    return toTex(c, [2, 2], false);
  });
const weathered = (color: string, metalness: number, roughness: number) =>
  new THREE.MeshStandardMaterial({ color, metalness, roughness: roughness * 1.35, roughnessMap: metalRoughTex() });

// ---------------- materials ----------------
export const M = {
  /** polished, lightly greased buffer contact face */
  get bufferHead() {
    return once("m_bufferHead", () => new THREE.MeshPhysicalMaterial({ color: "#a7abb1", metalness: 0.95, roughness: 0.26, roughnessMap: metalRoughTex(), clearcoat: 0.35, clearcoatRoughness: 0.4 }));
  },
  get brake() {
    return once("m_brake", () => weathered("#3b3530", 0.4, 0.75));
  },
  get red() {
    return once("m_red", () => new THREE.MeshPhysicalMaterial({ color: IR_RED, metalness: 0.3, roughness: 0.48, clearcoat: 0.35, clearcoatRoughness: 0.35 }));
  },
  get redDark() {
    return once("m_redDark", () => new THREE.MeshPhysicalMaterial({ color: IR_RED_DARK, metalness: 0.3, roughness: 0.5, clearcoat: 0.3 }));
  },
  get roof() {
    return once("m_roof", () => new THREE.MeshStandardMaterial({ color: "#8a8d91", metalness: 0.6, roughness: 0.45 }));
  },
  get under() {
    return once("m_under", () => weathered("#2a2927", 0.5, 0.62));
  },
  get iron() {
    return once("m_iron", () => weathered("#6a6e75", 0.8, 0.36));
  },
  get ironDark() {
    return once("m_ironDark", () => weathered("#45484e", 0.75, 0.42));
  },
  get steel() {
    return once("m_steel", () => new THREE.MeshStandardMaterial({ color: "#cfd3d8", metalness: 1, roughness: 0.16 }));
  },
  get spring() {
    return once("m_spring", () => weathered("#3d4046", 0.9, 0.26));
  },
  get wheel() {
    return once("m_wheel", () => weathered("#5c5d61", 0.9, 0.32));
  },
  get rail() {
    return once("m_rail", () => weathered("#6b5a4c", 0.7, 0.55));
  },
  get railHead() {
    return once("m_railHead", () => new THREE.MeshStandardMaterial({ color: "#d9dade", metalness: 1, roughness: 0.12 }));
  },
  get hatch() {
    return once("m_hatch", () => new THREE.MeshStandardMaterial({ map: hatchTex(), metalness: 0.5, roughness: 0.55, side: THREE.DoubleSide }));
  },
  get glass() {
    return once("m_glass", () => new THREE.MeshPhysicalMaterial({ color: "#0e171d", metalness: 0.2, roughness: 0.05, clearcoat: 1 }));
  },
  get alu() {
    return once("m_alu", () => new THREE.MeshStandardMaterial({ color: "#b9bcc0", metalness: 0.9, roughness: 0.3 }));
  },
  get rubber() {
    return once("m_rubber", () => new THREE.MeshStandardMaterial({ map: bellowsTex(), roughness: 0.9, metalness: 0 }));
  },
  get ghostWire() {
    return once("m_ghostWire", () => new THREE.MeshBasicMaterial({ color: "#ff2a2a", wireframe: true, transparent: true, opacity: 0.9, depthTest: false }));
  },
  get ghostFill() {
    return once("m_ghostFill", () => new THREE.MeshBasicMaterial({ color: "#ff1a1a", transparent: true, opacity: 0.25, depthTest: false, blending: THREE.AdditiveBlending }));
  },
  get marker() {
    return once("m_marker", () => new THREE.MeshStandardMaterial({ color: "#ff3a2a", emissive: "#ff2a1a", emissiveIntensity: 2.5 }));
  },
  get headlight() {
    return once("m_headlight", () => new THREE.MeshStandardMaterial({ color: "#fff6dc", emissive: "#fff2cc", emissiveIntensity: 4 }));
  },
};
