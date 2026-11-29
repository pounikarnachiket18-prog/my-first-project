import React from "react";
import { AbsoluteFill, Easing, OffthreadVideo, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import track from "./phone_track.json";
import { COL, DISPLAY, MONO, SANS } from "./theme";
import { LetterTile, SenderId, fade } from "./ui";

const BANK = "AX-ABCBNK-T";

/* ---------------- 1. HOOK: real phone + lock-screen SMS ---------------- */
const CLIP_START = 52;
const DW = 506; // design width of the phone screen UI
const DH = 1022;

const LockScreen: React.FC<{ f: number }> = ({ f }) => {
  const { fps } = useVideoConfig();
  const n = spring({ frame: f - 10, fps, config: { damping: 15, stiffness: 140 } });
  const ring = fade(f, 30, 40);
  const pulse = 1 + 0.08 * Math.sin((f - 30) / 4);
  // suffix centre inside the card (mono 0.6em, size 21, card padding 20, icon 48, gap 14)
  const tx = 20 + 48 + 14 + (BANK.length - 0.5) * 0.6 * 21;
  return (
    <div
      style={{
        width: DW,
        height: DH,
        background: "radial-gradient(ellipse at 50% 20%, #1B2440 0%, #090C16 60%, #04050A 100%)",
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div style={{ position: "absolute", top: 14, left: 30, right: 30, display: "flex", justifyContent: "space-between", fontFamily: SANS, fontSize: 15, color: "#E9ECF2" }}>
        <span>11:42</span>
        <span>●●●● 5G ▮</span>
      </div>
      <div style={{ position: "absolute", top: 90, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 300, fontSize: 104, color: "#F4F6FA", letterSpacing: -2 }}>
        11:42
      </div>
      <div style={{ position: "absolute", top: 222, width: "100%", textAlign: "center", fontFamily: SANS, fontSize: 19, color: "#C9CFDB" }}>
        Sunday, 29 November
      </div>
      <div
        style={{
          position: "absolute",
          top: 300,
          left: 14,
          width: DW - 28,
          transform: `translateY(${(1 - n) * -60}px)`,
          opacity: n,
        }}
      >
        <div
          style={{
            borderRadius: 24,
            background: "rgba(40,44,54,0.92)",
            padding: 20,
            display: "flex",
            gap: 14,
            boxShadow: "0 10px 30px rgba(0,0,0,.5)",
            position: "relative",
          }}
        >
          <div style={{ width: 48, height: 48, borderRadius: 24, background: "linear-gradient(160deg,#5AA9FF,#2563EB)", flexShrink: 0 }} />
          <div style={{ flex: 1 }}>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <SenderId id={BANK} size={21} glow={ring} />
              <span style={{ fontFamily: SANS, fontSize: 14, color: COL.sub }}>now</span>
            </div>
            <div style={{ fontFamily: SANS, fontSize: 17, color: "#D7DBE3", marginTop: 5, lineHeight: 1.35 }}>
              Rs 2,500 debited from A/c XX4821 on 29-Nov. Avl Bal: Rs 18,240.
            </div>
          </div>
          <div
            style={{
              position: "absolute",
              left: tx - 18,
              top: 20 + 13 - 18,
              width: 36,
              height: 36,
              borderRadius: 18,
              border: `3px solid ${COL.T}`,
              opacity: ring,
              transform: `scale(${pulse})`,
              boxShadow: `0 0 20px ${COL.T}`,
            }}
          />
        </div>
      </div>
      {/* glass reflection */}
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(125deg, rgba(255,255,255,0.07) 0%, rgba(255,255,255,0) 35%, rgba(255,255,255,0) 70%, rgba(255,255,255,0.04) 100%)" }} />
    </div>
  );
};

export const HookScene: React.FC = () => {
  const f = useCurrentFrame();
  const cf = Math.min(CLIP_START + f, track.frames.length - 1);
  const r = track.frames[Math.max(cf, track.first)];
  const on = interpolate(cf, [57, 66], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sx = (r.w + 8) / DW;
  const sy = (r.h + 8) / DH;
  // zoom towards the notification's suffix
  const ox = r.cx - r.w / 2 + (14 + 20 + 48 + 14 + (BANK.length - 0.5) * 12.6) * sx;
  const oy = r.cy - r.h / 2 + (300 + 33) * sy;
  const z = interpolate(f, [28, 150], [1, 2.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `${ox}px ${oy}px` }}>
        <OffthreadVideo src={staticFile("clips/phone.mp4")} startFrom={CLIP_START} muted />
        <div
          style={{
            position: "absolute",
            left: r.cx - DW / 2,
            top: r.cy - DH / 2,
            width: DW,
            height: DH,
            transform: `scale(${sx}, ${sy})`,
            borderRadius: 34,
            overflow: "hidden",
            opacity: on,
            boxShadow: "0 0 30px rgba(120,160,255,0.12)",
          }}
        >
          <LockScreen f={f} />
          {/* teardrop notch */}
          <div style={{ position: "absolute", top: -6, left: DW / 2 - 17, width: 34, height: 26, borderRadius: "0 0 17px 17px", background: "#050505" }} />
        </div>
      </AbsoluteFill>
      {/* cool screen glow onto the room */}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 54%, rgba(90,120,255,0.10), rgba(0,0,0,0) 45%)", opacity: on }} />
    </AbsoluteFill>
  );
};

/* ---------------- 2. INBOX ---------------- */
type Row = { id: string; name?: string; text: string; time: string; at?: number };
const NEW: Row[] = [
  { id: "VK-MUNCPL-G", text: "Property tax 2026-27 due on 31-Dec. Pay only via…", time: "now", at: 165 },
  { id: "JD-QUIKDL-S", text: "Your order #4521 is out for delivery today.", time: "now", at: 120 },
  { id: "VM-SHOPZY-P", text: "FLAT 50% OFF on everything! Sale ends tonight.", time: "now", at: 75 },
  { id: BANK, text: "Rs 2,500 debited from A/c XX4821 on 29-Nov.", time: "now", at: 30 },
];
const OLD: Row[] = [
  { id: "", name: "Mummy", text: "Khana kha liya?", time: "10:58" },
  { id: "", name: "Rahul", text: "Kal milte hain bhai 👍", time: "Yesterday" },
  { id: "", name: "Priya", text: "Photos bhej de", time: "Yesterday" },
  { id: "", name: "Papa", text: "Call me when free", time: "Fri" },
];
const ROW_H = 176;
const LIST_TOP = 420;

const InboxRow: React.FC<{ row: Row; glow: number; flash: number }> = ({ row, glow, flash }) => (
  <div style={{ height: ROW_H, display: "flex", alignItems: "center", gap: 30, padding: "0 50px", position: "relative" }}>
    <div style={{ position: "absolute", inset: "8px 24px", borderRadius: 28, background: `rgba(255,255,255,${0.07 * flash})` }} />
    <div
      style={{
        width: 104,
        height: 104,
        borderRadius: 52,
        flexShrink: 0,
        background: row.name ? "linear-gradient(160deg,#3A4256,#262B38)" : "linear-gradient(160deg,#5AA9FF,#2563EB)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: 42,
        color: "white",
      }}
    >
      {row.name ? row.name[0] : "✉"}
    </div>
    <div style={{ flex: 1, minWidth: 0 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        {row.name ? (
          <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, color: COL.text }}>{row.name}</span>
        ) : (
          <SenderId id={row.id} size={40} glow={glow} />
        )}
        <span style={{ fontFamily: SANS, fontSize: 27, color: COL.sub }}>{row.time}</span>
      </div>
      <div style={{ fontFamily: SANS, fontSize: 31, color: COL.sub, marginTop: 8, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
        {row.text}
      </div>
    </div>
  </div>
);

export const InboxScene: React.FC = () => {
  const f = useCurrentFrame(); // local; scene starts at global 140
  const { fps } = useVideoConfig();
  const enter = fade(f, 0, 12);
  const camZ = interpolate(f, [0, 310], [1.0, 1.07]) * interpolate(enter, [0, 1], [1.25, 1]);
  const scanY = interpolate(f, [205, 275], [LIST_TOP - 40, LIST_TOP + 4 * ROW_H + 40], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const scanOn = fade(f, 200, 208) * fade(f, 272, 285, 1, 0);
  // stacking: each arrived row pushes the list down
  const arrivals = NEW.map((r) => spring({ frame: f - (r.at ?? 0), fps, config: { damping: 16, stiffness: 150 } }));
  const ordered = [...NEW].sort((a, b) => (b.at ?? 0) - (a.at ?? 0)); // newest first (top)
  let y = LIST_TOP;
  const placed: { row: Row; y: number; a: number }[] = [];
  for (const r of ordered) {
    const a = arrivals[NEW.indexOf(r)];
    placed.push({ row: r, y, a });
    y += ROW_H * a;
  }
  OLD.forEach((r) => {
    placed.push({ row: r, y, a: 1 });
    y += ROW_H;
  });
  const label = fade(f, 230, 245);
  return (
    <AbsoluteFill style={{ background: "#07090F", opacity: enter, transform: `scale(${camZ})`, transformOrigin: "50% 40%" }}>
      <div style={{ position: "absolute", top: 40, left: 60, right: 60, display: "flex", justifyContent: "space-between", fontFamily: SANS, fontSize: 30, color: COL.text }}>
        <span style={{ fontWeight: 600 }}>11:42</span>
        <span>●●●● 5G ▮</span>
      </div>
      <div style={{ position: "absolute", top: 150, left: 60, fontFamily: DISPLAY, fontWeight: 800, fontSize: 76, color: COL.text }}>Messages</div>
      <div style={{ position: "absolute", top: 272, left: 50, right: 50, height: 88, borderRadius: 44, background: "#161A23", fontFamily: SANS, fontSize: 32, color: "#6E7584", display: "flex", alignItems: "center", paddingLeft: 40 }}>
        🔍  Search messages
      </div>
      {placed.map(({ row, y: ry, a }, i) => {
        const at = row.at ?? -999;
        const glowArrive = row.name ? 0 : fade(f, at + 4, at + 14);
        const passed = !row.name && scanY > ry + ROW_H * 0.4 ? 1 : 0;
        const glow = Math.min(1, 0.55 * glowArrive + 0.45 * passed * scanOn + (f > 285 ? 0.45 : 0));
        const flash = row.name ? 0 : fade(f, at, at + 6) * fade(f, at + 10, at + 40, 1, 0);
        return (
          <div key={i} style={{ position: "absolute", top: ry, left: 0, right: 0, opacity: row.name ? 0.75 : a, transform: `translateY(${(1 - a) * -40}px)` }}>
            <InboxRow row={row} glow={glow} flash={flash} />
          </div>
        );
      })}
      {/* scan line */}
      <div style={{ position: "absolute", left: 0, right: 0, top: scanY, height: 4, background: "linear-gradient(90deg, transparent, #9FD0FF, transparent)", boxShadow: "0 0 30px 8px rgba(140,190,255,.45)", opacity: scanOn }} />
      {/* SENDER ID label */}
      <div style={{ position: "absolute", top: LIST_TOP - 70, left: 184, fontFamily: MONO, fontSize: 26, letterSpacing: "0.3em", color: "#9FD0FF", opacity: label }}>
        ↓ SENDER ID
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- 3+4. TILES drop, then glitch "?" ---------------- */
const CATS = ["G", "P", "S", "T"] as const;
export const TILE_LAND = (i: number) => 4 + i * 18 + 8; // local frames when each tile lands

export const TilesScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..180 (global 450..630)
  const { fps } = useVideoConfig();
  const push = interpolate(f, [0, 180], [1, 1.12]);
  const q = fade(f, 92, 110);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #121828 0%, #05070C 65%)", transform: `scale(${push})` }}>
      <div style={{ position: "absolute", top: 380, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 900, fontSize: 620, color: "white", opacity: 0.07 * q * (1 + 0.3 * Math.sin(f / 3)), lineHeight: 1 }}>
        ?
      </div>
      {CATS.map((c, i) => {
        const s = spring({ frame: f - 4 - i * 18, fps, config: { damping: 11, stiffness: 170 } });
        const landed = f >= TILE_LAND(i);
        const glitch = f > 92 && random(`g${i}-${Math.floor(f / 2)}`) < 0.28;
        const gx = glitch ? (random(`x${i}-${f}`) - 0.5) * 40 : 0;
        const ring = landed ? fade(f, TILE_LAND(i), TILE_LAND(i) + 14, 1, 0) : 0;
        const x = 540 + (i - 1.5) * 238;
        return (
          <div key={c} style={{ position: "absolute", left: x - 105, top: 780, opacity: Math.min(1, s * 2) }}>
            <div style={{ transform: `translateY(${(1 - s) * -500}px) translateX(${gx}px)`, filter: glitch ? `drop-shadow(6px 0 0 rgba(255,0,60,.7)) drop-shadow(-6px 0 0 rgba(0,220,255,.7))` : undefined }}>
              <LetterTile letter={c} color={COL[c]} size={210} glow={landed ? 0.7 : 0.3} />
            </div>
            <div style={{ position: "absolute", left: -40, top: -40, width: 290, height: 290, borderRadius: 60, border: `3px solid ${COL[c]}`, opacity: ring, transform: `scale(${1.25 - 0.25 * ring})` }} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/* ---------------- 5. SENDER ID ANATOMY ---------------- */
export const AnatomyScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..180
  const chars = Math.floor(interpolate(f, [6, 40], [0, BANK.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const dim = fade(f, 52, 66, 1, 0.28);
  const hl = fade(f, 56, 66);
  const cyc = ["G", "P", "S", "T"] as const;
  const cur = f >= 112 && f < 168 ? cyc[Math.floor((f - 112) / 14) % 4] : "T";
  const col = COL[cur];
  const size = 120;
  const cw = size * 0.6;
  const startX = 540 - (BANK.length * cw) / 2;
  const tX = startX + (BANK.length - 0.5) * cw;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #10172A 0%, #04060B 70%)" }}>
      <div style={{ position: "absolute", top: 640, width: "100%", textAlign: "center", fontFamily: MONO, fontSize: 30, letterSpacing: "0.5em", color: "#8FA3C7", opacity: fade(f, 0, 10) }}>
        SENDER ID
      </div>
      <div style={{ position: "absolute", top: 730, left: startX, fontFamily: MONO, fontWeight: 700, fontSize: size, whiteSpace: "pre", color: COL.text }}>
        <span style={{ opacity: dim }}>{BANK.slice(0, Math.min(chars, BANK.length - 1))}</span>
        {chars >= BANK.length && (
          <span style={{ color: hl > 0 ? col : COL.text, textShadow: `0 0 ${40 * hl}px ${col}`, display: "inline-block", transform: `scale(${1 + 0.25 * hl})` }}>{cur}</span>
        )}
        {f % 16 < 8 && chars < BANK.length && <span style={{ color: "#8FA3C7" }}>▍</span>}
      </div>
      {/* bracket + label */}
      <div style={{ position: "absolute", left: tX - 50, top: 900, width: 100, height: 26, borderLeft: `4px solid ${col}`, borderRight: `4px solid ${col}`, borderBottom: `4px solid ${col}`, opacity: fade(f, 64, 76) }} />
      <div style={{ position: "absolute", left: tX - 200, width: 400, top: 952, textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 38, letterSpacing: "0.3em", color: col, opacity: fade(f, 70, 84), textShadow: `0 0 24px ${col}` }}>
        CATEGORY
      </div>
      <div style={{ position: "absolute", left: startX + 3 * cw, width: 6 * cw, top: 900, height: 26, borderLeft: "3px solid #4A5570", borderRight: "3px solid #4A5570", borderBottom: "3px solid #4A5570", opacity: fade(f, 64, 76) * 0.8 }} />
      <div style={{ position: "absolute", left: startX + 3 * cw - 60, width: 6 * cw + 120, top: 952, textAlign: "center", fontFamily: MONO, fontSize: 30, letterSpacing: "0.25em", color: "#6E7A96", opacity: fade(f, 70, 84) }}>
        COMPANY
      </div>
    </AbsoluteFill>
  );
};
