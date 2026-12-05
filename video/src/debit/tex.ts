// Procedural canvas textures. Deterministic (seeded) so every render worker
// draws identical frames. All card details are fictional and masked; the card
// carries no bank, network or channel branding.
import * as THREE from "three";
import { HI, IN, MONO } from "./fonts";

export const NAVY = "#14284d";
export const GOLD = "#c9a24a";
export const RED_GLOW = "#ff4a3d";
export const CYAN = "#4fd8ea";
export const OK_GREEN = "#36b37e";

export const CARD = { w: 8.56, h: 5.398, t: 0.076, r: 0.318 }; // cm, ISO/IEC 7810 ID-1
export const CARD_NUMBER = "4567 XXXX XXXX 8291";
export const CARD_NAME = "AARAV SHARMA";
export const CARD_EXP = "08/29";

export const rng = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const cache = new Map<string, unknown>();
export const once = <T,>(key: string, make: () => T): T => {
  if (!cache.has(key)) cache.set(key, make());
  return cache.get(key) as T;
};
const canvas = (w: number, h: number) => {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return [c, c.getContext("2d")!] as const;
};
const toTex = (c: HTMLCanvasElement, srgb = true, repeat?: [number, number]) => {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(...repeat);
  }
  return t;
};
const rr = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
};
/** contactless "waves" glyph centred at (x,y), size s */
const contactless = (g: CanvasRenderingContext2D, x: number, y: number, s: number, color: string, lw: number) => {
  g.save();
  g.strokeStyle = color;
  g.lineWidth = lw;
  g.lineCap = "round";
  for (let i = 0; i < 4; i++) {
    const r = s * (0.18 + i * 0.22);
    g.beginPath();
    g.arc(x - s * 0.45, y, r, -0.62, 0.62);
    g.stroke();
  }
  g.restore();
};

// ---------------------------------------------------------------- card
const PX = 240; // px per cm on card textures
export const cardFrontTex = (variant: "navy" | "blank" = "navy") =>
  once("cardF" + variant, () => {
    const Wp = Math.round(CARD.w * PX), Hp = Math.round(CARD.h * PX);
    const [c, g] = canvas(Wp, Hp);
    if (variant === "blank") {
      g.fillStyle = "#f2f0ea";
      g.fillRect(0, 0, Wp, Hp);
      g.fillStyle = "#c8442f";
      g.font = `500 ${0.5 * PX}px ${MONO}`;
      g.fillText(CARD_NUMBER, 0.75 * PX, 3.2 * PX);
      g.font = `500 ${0.26 * PX}px ${MONO}`;
      g.fillStyle = "rgba(200,68,47,0.7)";
      g.fillText(CARD_EXP, 0.75 * PX, 3.75 * PX);
      return toTex(c);
    }
    // matte navy with a soft diagonal sheen
    const gr = g.createLinearGradient(0, 0, Wp, Hp);
    gr.addColorStop(0, "#1d3766");
    gr.addColorStop(0.55, NAVY);
    gr.addColorStop(1, "#0d1c38");
    g.fillStyle = gr;
    g.fillRect(0, 0, Wp, Hp);
    // fine guilloche waves
    g.strokeStyle = "rgba(160,190,240,0.06)";
    g.lineWidth = 2;
    for (let k = 0; k < 26; k++) {
      g.beginPath();
      for (let x = 0; x <= Wp; x += 12) {
        const y = Hp * 0.15 + k * 34 + Math.sin(x / 140 + k * 0.4) * 40;
        if (x === 0) g.moveTo(x, y);
        else g.lineTo(x, y);
      }
      g.stroke();
    }
    // matte speckle
    const R = rng(7);
    for (let i = 0; i < 9000; i++) {
      g.fillStyle = `rgba(255,255,255,${R() * 0.025})`;
      g.fillRect(R() * Wp, R() * Hp, 2, 2);
    }
    contactless(g, 3.05 * PX, 2.06 * PX, 0.62 * PX, "rgba(225,232,245,0.9)", 0.06 * PX);
    // embossed number (shadow + highlight + face)
    const emb = (txt: string, x: number, y: number, size: number, weight = 600, spacing = 0) => {
      g.font = `${weight} ${size}px ${IN}`;
      (g as unknown as { letterSpacing: string }).letterSpacing = `${spacing}px`;
      g.fillStyle = "rgba(0,0,0,0.55)";
      g.fillText(txt, x + 3, y + 4);
      g.fillStyle = "rgba(255,255,255,0.35)";
      g.fillText(txt, x - 2, y - 2);
      g.fillStyle = "#e7ecf4";
      g.fillText(txt, x, y);
    };
    g.textBaseline = "alphabetic";
    emb(CARD_NUMBER, 0.72 * PX, 3.42 * PX, 0.56 * PX, 600, 0.06 * PX);
    g.font = `600 ${0.13 * PX}px ${IN}`;
    g.fillStyle = "rgba(231,236,244,0.85)";
    g.fillText("VALID", 4.55 * PX, 3.88 * PX);
    g.fillText("THRU", 4.55 * PX, 4.05 * PX);
    emb(CARD_EXP, 5.18 * PX, 4.06 * PX, 0.34 * PX, 600, 0.02 * PX);
    emb(CARD_NAME, 0.72 * PX, 4.75 * PX, 0.3 * PX, 600, 0.06 * PX);
    g.font = `700 ${0.2 * PX}px ${IN}`;
    g.fillStyle = "rgba(231,236,244,0.75)";
    (g as unknown as { letterSpacing: string }).letterSpacing = `${0.04 * PX}px`;
    g.fillText("DEBIT", 7.25 * PX, 4.78 * PX);
    return toTex(c);
  });

export const cardBackTex = () =>
  once("cardB", () => {
    const Wp = Math.round(CARD.w * PX), Hp = Math.round(CARD.h * PX);
    const [c, g] = canvas(Wp, Hp);
    const gr = g.createLinearGradient(0, 0, Wp, Hp);
    gr.addColorStop(0, "#1b3462");
    gr.addColorStop(1, "#0f1f3d");
    g.fillStyle = gr;
    g.fillRect(0, 0, Wp, Hp);
    // stripe drawn as its own mesh; leave a dark base under it
    g.fillStyle = "#0b0b0d";
    g.fillRect(0, 0.56 * PX, Wp, 1.27 * PX);
    // signature panel
    g.fillStyle = "#e3e0d6";
    g.fillRect(0.6 * PX, 2.2 * PX, 5.1 * PX, 0.62 * PX);
    g.strokeStyle = "rgba(150,140,120,0.35)";
    g.lineWidth = 3;
    for (let x = 0.6 * PX; x < 5.7 * PX; x += 22) {
      g.beginPath();
      g.moveTo(x, 2.2 * PX);
      g.lineTo(x + 30, 2.82 * PX);
      g.stroke();
    }
    g.fillStyle = "#f4f2ec";
    g.fillRect(5.85 * PX, 2.26 * PX, 0.95 * PX, 0.5 * PX);
    g.fillStyle = "#222";
    g.font = `italic 600 ${0.3 * PX}px ${IN}`;
    g.fillText("XXX", 5.98 * PX, 2.64 * PX);
    // fine print lines (unreadable)
    g.fillStyle = "rgba(220,228,240,0.45)";
    const R = rng(11);
    for (let i = 0; i < 6; i++) {
      const w = (0.55 + R() * 0.4) * 6.6 * PX;
      rr(g, 0.6 * PX, (3.25 + i * 0.26) * PX, w, 0.07 * PX, 0.03 * PX);
      g.fill();
    }
    return toTex(c);
  });

/** EMV contact plate: gold with the classic 8-pad layout */
export const chipTex = () =>
  once("chip", () => {
    const [c, g] = canvas(512, 420);
    const gr = g.createLinearGradient(0, 0, 512, 420);
    gr.addColorStop(0, "#f3d98f");
    gr.addColorStop(0.5, "#c99c43");
    gr.addColorStop(1, "#e8c46e");
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 420);
    g.strokeStyle = "#7a5a1c";
    g.lineWidth = 9;
    g.lineCap = "round";
    const L = (x1: number, y1: number, x2: number, y2: number) => {
      g.beginPath();
      g.moveTo(x1, y1);
      g.lineTo(x2, y2);
      g.stroke();
    };
    L(170, 0, 170, 140); L(342, 0, 342, 140);
    L(0, 140, 512, 140); L(0, 280, 512, 280);
    L(170, 280, 170, 420); L(342, 280, 342, 420);
    L(170, 140, 170, 210); L(342, 140, 342, 210);
    L(170, 210, 342, 210);
    // brushed micro-scratches
    const R = rng(3);
    g.strokeStyle = "rgba(255,255,255,0.12)";
    g.lineWidth = 1;
    for (let i = 0; i < 260; i++) {
      const x = R() * 512, y = R() * 420;
      L(x, y, x + 30 + R() * 40, y + (R() - 0.5) * 3);
    }
    return toTex(c);
  });

/** silicon die under the contacts: circuitry, CPU block, memory banks */
export const dieTex = () =>
  once("die", () => {
    const S = 1024;
    const [c, g] = canvas(S, S);
    g.fillStyle = "#0b1420";
    g.fillRect(0, 0, S, S);
    const R = rng(21);
    // traces
    for (let i = 0; i < 160; i++) {
      g.strokeStyle = `rgba(79,216,234,${0.15 + R() * 0.35})`;
      g.lineWidth = 2 + R() * 3;
      let x = R() * S, y = R() * S;
      g.beginPath();
      g.moveTo(x, y);
      for (let k = 0; k < 4; k++) {
        if (R() < 0.5) x += (R() - 0.5) * 300;
        else y += (R() - 0.5) * 300;
        g.lineTo(x, y);
      }
      g.stroke();
    }
    const block = (x: number, y: number, w: number, h: number, label: string, fill: string) => {
      g.fillStyle = fill;
      rr(g, x, y, w, h, 10);
      g.fill();
      g.strokeStyle = CYAN;
      g.lineWidth = 4;
      g.stroke();
      // memory-cell grid
      g.strokeStyle = "rgba(79,216,234,0.25)";
      g.lineWidth = 1.5;
      for (let i = x + 14; i < x + w - 6; i += 16) {
        g.beginPath(); g.moveTo(i, y + 8); g.lineTo(i, y + h - 8); g.stroke();
      }
      g.fillStyle = "#dffbff";
      g.font = `700 34px ${MONO}`;
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(label, x + w / 2, y + h / 2);
    };
    block(330, 330, 364, 364, "CPU", "#10283a");
    block(80, 90, 300, 170, "ROM", "#0f2233");
    block(640, 90, 300, 170, "RAM", "#0f2233");
    block(80, 760, 300, 170, "EEPROM", "#0f2233");
    block(640, 760, 300, 170, "CRYPTO", "#1a2b3d");
    // bond pads around the edge
    g.fillStyle = "#d9b45a";
    for (let i = 0; i < 12; i++) {
      g.fillRect(40 + i * 82, 12, 34, 34);
      g.fillRect(40 + i * 82, S - 46, 34, 34);
    }
    return toTex(c);
  });

/** additive glow outline (rounded rect) for callouts */
export const glowRectTex = (color: string, aspect: number) =>
  once("glow" + color + aspect.toFixed(2), () => {
    const h = 520, w = Math.round(520 * aspect);
    const pad = 46;
    const [c, g] = canvas(w + pad * 2, h + pad * 2);
    g.translate(pad, pad);
    for (const [blur, lw, a] of [[34, 10, 0.9], [14, 7, 1], [0, 5, 1]] as const) {
      g.shadowColor = color;
      g.shadowBlur = blur;
      g.strokeStyle = blur === 0 ? "#ffd9d2" : color;
      g.globalAlpha = a;
      g.lineWidth = lw;
      rr(g, 6, 6, w - 12, h - 12, 26);
      g.stroke();
    }
    if (color === CYAN) {
      g.globalAlpha = 1;
      g.shadowBlur = 0;
      g.strokeStyle = "#e6fdff";
      g.lineWidth = 4;
      rr(g, 6, 6, w - 12, h - 12, 26);
      g.stroke();
    }
    const t = toTex(c);
    return { tex: t, padFrac: [pad / (w + pad * 2), pad / (h + pad * 2)] as [number, number] };
  });

// ---------------------------------------------------------------- POS screens
export type PosState = "amount" | "approved" | "swipe" | "processing" | "blank";
export const posScreenTex = (state: PosState, amount = "₹2,499.00") =>
  once("pos" + state + amount, () => {
    const Wp = 640, Hp = 470;
    const [c, g] = canvas(Wp, Hp);
    g.fillStyle = "#f4f5f2";
    g.fillRect(0, 0, Wp, Hp);
    g.textAlign = "center";
    g.textBaseline = "middle";
    // status bar
    g.fillStyle = "#c9ccc6";
    g.fillRect(0, 0, Wp, 34);
    g.fillStyle = "#4a4d48";
    g.font = `600 20px ${IN}`;
    g.textAlign = "left";
    g.fillText("12:41", 16, 18);
    g.textAlign = "right";
    g.fillText("4G ▮▮▮  85%", Wp - 16, 18);
    g.textAlign = "center";
    if (state === "blank") return toTex(c);
    if (state === "amount" || state === "processing") {
      g.fillStyle = "#6b6f68";
      g.font = `600 26px ${IN}`;
      g.fillText("TOTAL  ·  कुल राशि", Wp / 2, 92);
      g.fillStyle = "#121412";
      g.font = `800 96px ${IN}`;
      g.fillText(amount, Wp / 2, 190);
      g.fillStyle = "#6b6f68";
      g.font = `500 26px ${IN}`;
      g.fillText(state === "processing" ? "Processing…" : "Insert, tap or swipe card", Wp / 2, 300);
      if (state === "amount") contactless(g, Wp / 2 + 16, 378, 70, "#6b6f68", 7);
      else {
        for (let i = 0; i < 3; i++) {
          g.fillStyle = `rgba(30,90,200,${0.35 + i * 0.3})`;
          g.beginPath();
          g.arc(Wp / 2 - 40 + i * 40, 380, 12, 0, Math.PI * 2);
          g.fill();
        }
      }
    }
    if (state === "approved") {
      g.fillStyle = OK_GREEN;
      g.beginPath();
      g.arc(Wp / 2, 150, 72, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "#fff";
      g.lineWidth = 16;
      g.lineCap = "round";
      g.lineJoin = "round";
      g.beginPath();
      g.moveTo(Wp / 2 - 34, 152);
      g.lineTo(Wp / 2 - 8, 178);
      g.lineTo(Wp / 2 + 38, 124);
      g.stroke();
      g.fillStyle = "#121412";
      g.font = `800 56px ${IN}`;
      g.fillText("Approved", Wp / 2, 282);
      g.fillStyle = "#4f534d";
      g.font = `600 34px ${IN}`;
      g.fillText(amount, Wp / 2, 340);
      g.font = `500 24px ${HI}`;
      g.fillStyle = "#6b6f68";
      g.fillText("भुगतान सफल", Wp / 2, 392);
    }
    if (state === "swipe") {
      g.fillStyle = "#121412";
      g.font = `800 70px ${IN}`;
      g.fillText("₹2,499.00", Wp / 2, 110);
      // card + arrow icon
      g.fillStyle = "#2a4f9a";
      rr(g, Wp / 2 - 90, 175, 150, 96, 12);
      g.fill();
      g.fillStyle = "#111";
      g.fillRect(Wp / 2 - 90, 195, 150, 22);
      g.strokeStyle = "#2a6fe0";
      g.lineWidth = 9;
      g.beginPath();
      g.moveTo(Wp / 2 + 90, 180);
      g.lineTo(Wp / 2 + 90, 268);
      g.moveTo(Wp / 2 + 70, 246);
      g.lineTo(Wp / 2 + 90, 268);
      g.lineTo(Wp / 2 + 110, 246);
      g.stroke();
      g.fillStyle = "#4f534d";
      g.font = `600 30px ${IN}`;
      g.fillText("Please swipe card", Wp / 2, 335);
      g.font = `500 26px ${HI}`;
      g.fillText("कृपया कार्ड स्वाइप करें", Wp / 2, 382);
    }
    return toTex(c);
  });

// ---------------------------------------------------------------- petrol pump
/** dispenser read-out: amount, volume, rate (₹/L) in red segment digits */
export const pumpDisplayTex = (amount: string, litres: string) =>
  once("pd" + amount + litres, () => {
    const Wp = 900, Hp = 760;
    const [c, g] = canvas(Wp, Hp);
    g.fillStyle = "#e9e8e3";
    g.fillRect(0, 0, Wp, Hp);
    g.fillStyle = "#121212";
    rr(g, 30, 30, Wp - 60, Hp - 60, 22);
    g.fill();
    const rows: [string, string, string][] = [
      ["AMOUNT", "राशि ₹", amount],
      ["VOLUME", "लीटर", litres],
      ["RATE", "₹ / L", "94.72"],
    ];
    rows.forEach(([en, hi, val], i) => {
      const y = 140 + i * 215;
      g.fillStyle = "#9a9a96";
      g.textAlign = "left";
      g.textBaseline = "middle";
      g.font = `700 34px ${IN}`;
      g.fillText(en, 70, y - 22);
      g.font = `600 30px ${HI}`;
      g.fillText(hi, 70, y + 26);
      g.fillStyle = "#1e0b0a";
      rr(g, 300, y - 75, 540, 150, 10);
      g.fill();
      g.font = `700 112px ${MONO}`;
      g.textAlign = "right";
      g.fillStyle = "rgba(255,60,40,0.12)";
      g.fillText("8888.88".slice(-val.length), 815, y + 6);
      g.shadowColor = "#ff3b26";
      g.shadowBlur = 18;
      g.fillStyle = "#ff5a3c";
      g.fillText(val, 815, y + 6);
      g.shadowBlur = 0;
    });
    return toTex(c);
  });

export type PumpScreen = "insert" | "error" | "approved" | "reading";
export const pumpScreenTex = (state: PumpScreen) =>
  once("ps" + state, () => {
    const Wp = 520, Hp = 380;
    const [c, g] = canvas(Wp, Hp);
    g.fillStyle = "#eef0ec";
    g.fillRect(0, 0, Wp, Hp);
    g.textAlign = "center";
    g.textBaseline = "middle";
    if (state === "insert" || state === "reading") {
      g.fillStyle = "#1c1e1b";
      g.font = `700 46px ${IN}`;
      g.fillText(state === "insert" ? "Insert card" : "Reading card…", Wp / 2, 120);
      g.fillStyle = "#666a63";
      g.font = `500 32px ${HI}`;
      g.fillText(state === "insert" ? "कार्ड डालें" : "कृपया रुकें", Wp / 2, 180);
      g.fillStyle = "#2a6fe0";
      g.beginPath();
      g.moveTo(Wp / 2 - 30, 250);
      g.lineTo(Wp / 2 + 30, 250);
      g.lineTo(Wp / 2, 300);
      g.closePath();
      g.fill();
    }
    if (state === "error") {
      g.fillStyle = "#d1372b";
      g.font = `700 44px ${IN}`;
      g.fillText("Chip read error", Wp / 2, 95);
      g.fillStyle = "#1c1e1b";
      g.font = `600 36px ${IN}`;
      g.fillText("Please swipe card", Wp / 2, 160);
      g.fillStyle = "#666a63";
      g.font = `500 30px ${HI}`;
      g.fillText("कृपया कार्ड स्वाइप करें", Wp / 2, 210);
      g.strokeStyle = "#2a6fe0";
      g.lineWidth = 10;
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(Wp / 2 - 80, 290);
      g.lineTo(Wp / 2 + 80, 290);
      g.moveTo(Wp / 2 + 50, 265);
      g.lineTo(Wp / 2 + 80, 290);
      g.lineTo(Wp / 2 + 50, 315);
      g.stroke();
    }
    if (state === "approved") {
      g.fillStyle = OK_GREEN;
      g.beginPath();
      g.arc(Wp / 2, 130, 60, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "#fff";
      g.lineWidth = 13;
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(Wp / 2 - 28, 132);
      g.lineTo(Wp / 2 - 6, 154);
      g.lineTo(Wp / 2 + 32, 108);
      g.stroke();
      g.fillStyle = "#1c1e1b";
      g.font = `700 46px ${IN}`;
      g.fillText("Approved", Wp / 2, 238);
      g.fillStyle = "#666a63";
      g.font = `500 28px ${IN}`;
      g.fillText("Lift nozzle to begin", Wp / 2, 290);
    }
    return toTex(c);
  });

// ---------------------------------------------------------------- crooks' laptop
const CITIES = ["MUMBAI", "DELHI", "PUNE", "JAIPUR", "LUCKNOW", "INDORE", "NAGPUR", "SURAT", "PATNA", "BHOPAL", "KOCHI", "NASHIK"];
export const laptopScreenTex = () =>
  once("lap", () => {
    const Wp = 1280, Hp = 800;
    const [c, g] = canvas(Wp, Hp);
    g.fillStyle = "#0a0c0e";
    g.fillRect(0, 0, Wp, Hp);
    g.fillStyle = "#e8e8e8";
    g.font = `700 44px ${IN}`;
    g.fillText("212 cards", 60, 80);
    g.fillStyle = "#7a7f86";
    g.font = `500 22px ${MONO}`;
    g.fillText("NUMBER", 60, 130);
    g.fillText("EXP", 650, 130);
    g.fillText("LOCATION", 820, 130);
    const R = rng(5);
    for (let i = 0; i < 12; i++) {
      const y = 180 + i * 50;
      const mine = i === 3;
      if (mine) {
        g.fillStyle = "rgba(200,40,30,0.45)";
        g.fillRect(40, y - 32, Wp - 80, 46);
      }
      const num = mine ? CARD_NUMBER : `${4000 + Math.floor(R() * 999)} XXXX XXXX ${1000 + Math.floor(R() * 8999)}`;
      const exp = mine ? CARD_EXP : `${String(1 + Math.floor(R() * 12)).padStart(2, "0")}/${27 + Math.floor(R() * 4)}`;
      g.fillStyle = mine ? "#ffd2cc" : "#c9cdd2";
      g.font = `500 30px ${MONO}`;
      g.fillText(num, 60, y);
      g.fillText(exp, 650, y);
      g.fillText(CITIES[i], 820, y);
    }
    return toTex(c);
  });

// ---------------------------------------------------------------- misc
let cassettePhoto: HTMLImageElement | null = null;
export const loadCassettePhoto = (src: string) =>
  new Promise<void>((res) => {
    const im = new Image();
    im.onload = () => {
      cassettePhoto = im;
      res();
    };
    im.onerror = () => res();
    im.src = src;
  });

/** cassette label: "Bauni Ki Yaade" title + small photo */
export const cassetteLabelTex = () =>
  once("cass", () => {
    const [c, g] = canvas(1000, 620);
    g.fillStyle = "#1a1a1c";
    g.fillRect(0, 0, 1000, 620);
    g.fillStyle = "#e9e3d2";
    rr(g, 50, 36, 900, 440, 18);
    g.fill();
    g.fillStyle = "#c0392b";
    g.fillRect(50, 132, 900, 10);
    g.fillStyle = "#e0a526";
    g.fillRect(50, 146, 900, 6);
    g.fillStyle = "#555";
    g.font = `800 46px ${IN}`;
    g.fillText("A", 78, 92);
    g.font = `600 28px ${MONO}`;
    g.fillText("C90", 852, 92);
    g.fillStyle = "#1f2a44";
    g.font = `italic 800 66px ${IN}`;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("Bauni Ki Yaade", 500, 88);
    // tape window
    g.fillStyle = "#2b2420";
    rr(g, 300, 190, 400, 130, 65);
    g.fill();
    // photo, bottom-left of the label, with a white print border
    const px = 66, py = 300, ps = 150;
    g.fillStyle = "#ffffff";
    g.fillRect(px - 8, py - 8, ps + 16, ps + 16);
    if (cassettePhoto) g.drawImage(cassettePhoto, px, py, ps, ps);
    g.fillStyle = "#555";
    g.font = `italic 600 30px ${IN}`;
    g.textAlign = "left";
    g.fillText("Vol. 1", 760, 430);
    return toTex(c);
  });

/** soft-focus kirana shelves (Indian corner shop) for the POS backdrop */
export const kiranaTex = () =>
  once("kirana", () => {
    const Wp = 2048, Hp = 1024;
    const [c, g] = canvas(Wp, Hp);
    g.fillStyle = "#3a2d22";
    g.fillRect(0, 0, Wp, Hp);
    const R = rng(42);
    const packs = ["#d8452c", "#f2b230", "#2f8f5b", "#e7e1cf", "#2f5fa8", "#c2185b", "#f39c12", "#8e6e3c", "#5aa0c8", "#e8d35a"];
    for (let s = 0; s < 4; s++) {
      const y = 60 + s * 250;
      g.fillStyle = "#5b4330";
      g.fillRect(0, y + 200, Wp, 26); // wooden shelf lip
      let x = 10;
      while (x < Wp) {
        const w = 50 + R() * 110, h = 90 + R() * 110;
        const kind = R();
        g.fillStyle = packs[Math.floor(R() * packs.length)];
        if (kind < 0.18) {
          // steel dabba / jar
          const gr = g.createLinearGradient(x, 0, x + w, 0);
          gr.addColorStop(0, "#8f9296");
          gr.addColorStop(0.4, "#e4e6e8");
          gr.addColorStop(1, "#6f7276");
          g.fillStyle = gr;
          rr(g, x, y + 200 - h, w, h, 14);
        } else if (kind < 0.35) {
          // pouch
          rr(g, x, y + 200 - h, w, h, 22);
        } else {
          g.beginPath();
          g.rect(x, y + 200 - h, w, h);
        }
        g.fill();
        g.fillStyle = "rgba(255,255,255,0.25)";
        g.fillRect(x + w * 0.15, y + 200 - h * 0.7, w * 0.6, h * 0.16);
        x += w + 6 + R() * 10;
      }
    }
    // marigold toran along the top
    for (let x = 0; x < Wp; x += 34) {
      g.fillStyle = R() < 0.5 ? "#f29a12" : "#f6c21c";
      g.beginPath();
      g.arc(x, 26 + Math.sin(x / 120) * 14, 18, 0, Math.PI * 2);
      g.fill();
    }
    // bake the blur (shop is far behind the counter)
    const [c2, g2] = canvas(Wp, Hp);
    g2.filter = "blur(14px) brightness(0.7) saturate(0.85)";
    g2.drawImage(c, 0, 0);
    return toTex(c2);
  });

export const counterTex = () =>
  once("counter", () => {
    const [c, g] = canvas(1024, 1024);
    g.fillStyle = "#cfcbc3";
    g.fillRect(0, 0, 1024, 1024);
    const R = rng(9);
    for (let i = 0; i < 26000; i++) {
      const v = 180 + R() * 50;
      g.fillStyle = `rgba(${v},${v - 4},${v - 10},0.25)`;
      g.fillRect(R() * 1024, R() * 1024, 2, 2);
    }
    return toTex(c, true, [3, 3]);
  });
