/** 0:00–0:15 — hook on the real phone, then the floating inbox. */
import React from "react";
import { AbsoluteFill, OffthreadVideo, random, spring, staticFile, useCurrentFrame } from "remotion";
import track from "../sms/phone_track.json";
import { COL, DISPLAY, MONO, SANS } from "../sms/theme";
import { NotifCard, cardSuffix } from "./cards";
import C from "./cues.json";
import { Flare, Obj, Stage, clamp01, ease, easeOut, kf, prog, project } from "./three";

export const BANK = "AX-ABCBNK-T";
export const BANK_BODY = "Rs 2,500 debited from A/c XX4821 on 29-Nov. Avl Bal: Rs 18,240.";

/* ---------------- HOOK ---------------- */
const CLIP_START = 52;
const DW = 506;
const DH = 1022;
const CARD_TOP = 300;
const CARD_LEFT = 14;
const CARD_K = (DW - 28) / 940; // NotifCard is laid out at 940px and scaled into the phone

const hookGeom = (f: number) => {
  const cf = Math.min(CLIP_START + f, track.frames.length - 1);
  // interpolate the tracked screen rect (fractional frames happen in time-warped cuts)
  const c0 = Math.max(Math.floor(cf), track.first);
  const c1 = Math.min(c0 + 1, track.frames.length - 1);
  const u = Math.max(0, Math.min(1, cf - c0));
  const A = track.frames[c0];
  const B = track.frames[c1];
  const r = { cx: A.cx + (B.cx - A.cx) * u, cy: A.cy + (B.cy - A.cy) * u, w: A.w + (B.w - A.w) * u, h: A.h + (B.h - A.h) * u };
  const sx = (r.w + 8) / DW;
  const sy = (r.h + 8) / DH;
  const sfx = cardSuffix(BANK);
  // suffix "T" in screen space before zoom
  const tx = r.cx - r.w / 2 + (CARD_LEFT + sfx.x * CARD_K) * sx;
  const ty = r.cy - r.h / 2 + (CARD_TOP + sfx.y * CARD_K) * sy;
  const z = kf(f, [
    [0, 1.0],
    [24, 1.03],
    [C.hook.lift, 1.95],
  ]);
  const rz = kf(f, [
    [0, -2.4],
    [C.hook.lift, 0],
  ]);
  return { r, cf, sx, sy, tx, ty, z, rz };
};

const LockScreen2: React.FC<{ f: number; showCard: boolean }> = ({ f, showCard }) => {
  const t = f - (C.hook.notif - 0);
  const ring = prog(f, C.hook.flare - 2, C.hook.flare + 8, easeOut);
  const sfx = cardSuffix(BANK);
  const tx = CARD_LEFT + sfx.x * CARD_K;
  const ty = CARD_TOP + sfx.y * CARD_K;
  const glass = kf(f, [
    [20, -60],
    [110, 160],
  ]);
  return (
    <div style={{ width: DW, height: DH, position: "relative", overflow: "hidden", background: "radial-gradient(ellipse at 50% 18%, #22305A 0%, #0B1020 55%, #04050A 100%)" }}>
      {/* wallpaper light */}
      <div style={{ position: "absolute", left: -100, top: 520, width: 700, height: 600, borderRadius: "50%", background: "radial-gradient(circle, rgba(76,155,255,0.18), transparent 60%)" }} />
      <div style={{ position: "absolute", top: 14, left: 30, right: 30, display: "flex", justifyContent: "space-between", fontFamily: SANS, fontSize: 15, color: "#E9ECF2" }}>
        <span>11:42</span>
        <span>●●●● 5G ▮</span>
      </div>
      <div style={{ position: "absolute", top: 86, width: "100%", textAlign: "center", fontFamily: DISPLAY, fontWeight: 200, fontSize: 108, color: "#F4F6FA", letterSpacing: -3, transform: `translateY(${(1 - prog(f, 4, 20, easeOut)) * 14}px)`, opacity: prog(f, 4, 16) }}>
        11:42
      </div>
      <div style={{ position: "absolute", top: 222, width: "100%", textAlign: "center", fontFamily: SANS, fontSize: 19, color: "#C9CFDB", opacity: prog(f, 8, 18) }}>
        Sunday, 29 November
      </div>
      {showCard && (
        <div style={{ position: "absolute", left: CARD_LEFT, top: CARD_TOP, width: 940, transformOrigin: "0 0", transform: `scale(${CARD_K})` }}>
          <NotifCard sender={BANK} body={BANK_BODY} t={t} from="above" tilt={0} />
        </div>
      )}
      {showCard && (
        <div
          style={{
            position: "absolute",
            left: tx - 17,
            top: ty - 17,
            width: 34,
            height: 34,
            borderRadius: 17,
            border: `2.5px solid ${COL.T}`,
            opacity: ring,
            transform: `scale(${(2.2 - 1.2 * ring) * (1 + 0.06 * Math.sin(f / 4))})`,
            boxShadow: `0 0 14px ${COL.T}, inset 0 0 8px ${COL.T}`,
          }}
        />
      )}
      {/* lamp reflection sliding across the glass as the camera moves */}
      <div style={{ position: "absolute", top: -200, bottom: -200, left: `${glass}%`, width: "35%", background: "linear-gradient(100deg, transparent, rgba(255,226,190,0.10), transparent)", transform: "skewX(-24deg)" }} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(135deg, rgba(255,255,255,0.06) 0%, transparent 30%, transparent 75%, rgba(255,255,255,0.03) 100%)" }} />
    </div>
  );
};

export const HookScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = hookGeom(f);
  const on = clamp01((g.cf - 57) / 8);
  const ox = g.tx;
  const oy = g.ty;
  const lifting = f >= C.hook.lift;
  const dive = prog(f, C.hook.lift, 148);
  const camT = `translate(${(1 - prog(f, 0, C.hook.lift)) * 18}px, 0px) rotate(${g.rz}deg) scale(${g.z})`;
  // where the T ends up on screen
  const flareX = ox;
  const flareY = oy;
  const flareA = prog(f, C.hook.flare - 1, C.hook.flare + 3) * (1 - prog(f, C.hook.flare + 6, C.hook.flare + 34));

  return (
    <AbsoluteFill style={{ backgroundColor: "black", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: camT, transformOrigin: `${ox}px ${oy}px` }}>
        {/* sharp plate */}
        <OffthreadVideo src={staticFile("clips/phone.mp4")} startFrom={CLIP_START} muted style={{ filter: `brightness(${1 - 0.6 * dive})` }} />
        {/* tilt-shift depth of field: blurred copy masked to the edges */}
        <AbsoluteFill style={{ maskImage: "radial-gradient(ellipse 30% 33% at 50% 54%, transparent 55%, black 100%)", WebkitMaskImage: "radial-gradient(ellipse 30% 33% at 50% 54%, transparent 55%, black 100%)" }}>
          <OffthreadVideo src={staticFile("clips/phone.mp4")} startFrom={CLIP_START} muted style={{ filter: `blur(9px) brightness(${0.85 - 0.5 * dive})` }} />
        </AbsoluteFill>
        <div
          style={{
            position: "absolute",
            left: g.r.cx - DW / 2,
            top: g.r.cy - DH / 2,
            width: DW,
            height: DH,
            transform: `scale(${g.sx}, ${g.sy})`,
            borderRadius: 34,
            overflow: "hidden",
            opacity: on,
            filter: `brightness(${0.5 + 0.5 * on})`,
          }}
        >
          <LockScreen2 f={f} showCard={!lifting} />
          <div style={{ position: "absolute", top: -6, left: DW / 2 - 17, width: 34, height: 26, borderRadius: "0 0 17px 17px", background: "#050505" }} />
        </div>
        {/* screen light spilling onto the wood */}
        <div style={{ position: "absolute", left: g.r.cx - 520, top: g.r.cy - 760, width: 1040, height: 1520, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(110,140,255,0.16), transparent 62%)", opacity: on, mixBlendMode: "screen" }} />
      </AbsoluteFill>
      {/* lamp haze, top-left */}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 6% 3%, rgba(255,196,120,0.32) 0%, rgba(255,170,90,0.08) 28%, transparent 50%)", mixBlendMode: "screen", opacity: (0.85 + 0.15 * Math.sin(f / 9)) * (1 - dive) }} />
      {/* foreground dust: moves faster than the plate = parallax */}
      <AbsoluteFill style={{ transform: `scale(${1 + (g.z - 1) * 1.35})`, transformOrigin: `${ox}px ${oy}px`, opacity: 1 - dive }}>
        {new Array(26).fill(0).map((_, i) => {
          const x = random(`hd${i}`) * 700;
          const y = (random(`hy${i}`) * 900 + f * (0.4 + random(`hv${i}`) * 0.8)) % 900;
          const r = 2 + random(`hr${i}`) * 7;
          const b = random(`hb${i}`) > 0.6;
          return <div key={i} style={{ position: "absolute", left: x, top: y, width: r * (b ? 3 : 1), height: r * (b ? 3 : 1), borderRadius: "50%", background: b ? "radial-gradient(circle, rgba(255,214,160,.35), transparent 70%)" : "rgba(255,222,180,.55)" }} />;
        })}
      </AbsoluteFill>
      {/* dive: room falls into the inbox's darkness */}
      <AbsoluteFill style={{ background: "#06080E", opacity: prog(f, C.hook.lift + 6, 150) }} />
      <Flare x={flareX} y={flareY} color={COL.T} a={flareA} w={1000} />
    </AbsoluteFill>
  );
};


/** Top layer: the bank notification lifts off the phone and lands as the inbox's first row. */
export const LiftCard: React.FC = () => {
  const f = useCurrentFrame() + C.hook.lift; // global frame
  const g = hookGeom(f);
  const L0 = g.r.cx - g.r.w / 2 + CARD_LEFT * g.sx;
  const T0 = g.r.cy - g.r.h / 2 + CARD_TOP * g.sy;
  const W0 = (DW - 28) * g.sx;
  const zL = g.tx + (L0 - g.tx) * g.z;
  const zT = g.ty + (T0 - g.ty) * g.z;
  const zW = W0 * g.z;
  const p = prog(f, C.hook.lift, 150, ease);
  const L = zL + (INBOX_ROW0.x - zL) * p;
  const T = zT + (INBOX_ROW0.y - zT) * p;
  const W = zW + (INBOX_ROW0.w - zW) * p;
  const bump = 1 + 0.08 * Math.sin(p * Math.PI);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: L, top: T, width: 940, transformOrigin: "0 0", transform: `scale(${(W / 940) * bump})`, opacity: 1 - prog(f, 150, 155), filter: `drop-shadow(0 ${30 * Math.sin(p * Math.PI)}px 40px rgba(0,0,0,.6))` }}>
        <NotifCard sender={BANK} body={BANK_BODY} t={200} tilt={0} />
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- INBOX: floating screen in a dark space ---------------- */
type Row = { id: string; name?: string; text: string; time: string; at: number };
const NEW: Row[] = [
  { id: "VK-MUNCPL-G", text: "Property tax 2026-27 due on 31-Dec. Pay only via…", time: "now", at: C.inbox.G },
  { id: "JD-QUIKDL-S", text: "Your order #4521 is out for delivery today.", time: "now", at: C.inbox.S },
  { id: "VM-SHOPZY-P", text: "FLAT 50% OFF on everything! Sale ends tonight.", time: "now", at: C.inbox.P },
  { id: BANK, text: "Rs 2,500 debited from A/c XX4821 on 29-Nov.", time: "now", at: 150 },
];
const OLD: Row[] = [
  { id: "", name: "Mummy", text: "Khana kha liya?", time: "10:58", at: 0 },
  { id: "", name: "Rahul", text: "Kal milte hain bhai", time: "Yesterday", at: 0 },
  { id: "", name: "Priya", text: "Photos bhej de", time: "Yesterday", at: 0 },
  { id: "", name: "Papa", text: "Call me when free", time: "Fri", at: 0 },
];
const ROW_H = 176;
const LIST_TOP = 420;
const PANEL_S = 0.9;
const SUFFIX_X = 184 + 10.5 * 0.6 * 40; // design x of the suffix column
export const INBOX_ROW0 = { x: 540 - 540 * PANEL_S + 20, y: 960 + (LIST_TOP - 960) * PANEL_S + 6, w: 1080 * PANEL_S - 40 };

export const inboxCam = (g: number) => {
  const l = g - C.inbox.start;
  return {
    ry: kf(l, [
      [15, 0],
      [80, -11],
      [200, 9],
      [C.inbox.push - C.inbox.start, 0],
    ]),
    rx: kf(l, [
      [15, 0],
      [80, 7],
      [200, 5],
      [C.inbox.push - C.inbox.start, 0],
    ]),
    x: kf(l, [
      [C.inbox.push - C.inbox.start, 0],
      [315, (SUFFIX_X - 540) * PANEL_S],
    ]),
    y: kf(l, [
      [C.inbox.push - C.inbox.start, 0],
      [315, (LIST_TOP + 2 * ROW_H - 960) * PANEL_S],
    ]),
    dolly: kf(l, [
      [C.inbox.push - C.inbox.start, 0],
      [315, 620],
    ]),
  };
};

/** Row order (top→bottom) and screen positions of each suffix at a given global frame. */
export const inboxSuffixScreen = (g: number) => {
  const cam = inboxCam(g);
  const ordered = [...NEW].sort((a, b) => b.at - a.at);
  return ordered.map((r, i) => {
    const y = (LIST_TOP + i * ROW_H + 62 - 960) * PANEL_S;
    return { cat: r.id.slice(-1), ...projectInbox([(SUFFIX_X - 540) * PANEL_S, y, 0], cam) };
  });
};
const projectInbox = (p: [number, number, number], cam: ReturnType<typeof inboxCam>) => project(p, cam);

const InboxRow2: React.FC<{ row: Row; t: number; glow: number; ping: number }> = ({ row, t, glow, ping }) => {
  const isNew = !row.name;
  const typed = isNew ? Math.floor(clamp01((t - 3) / 12) * row.id.length) : row.id.length;
  const cat = row.id.slice(-1) as "G" | "P" | "S" | "T";
  const c = isNew ? COL[cat] : COL.text;
  const pop = isNew ? spring({ frame: t, fps: 30, config: { damping: 10, stiffness: 200 } }) : 1;
  return (
    <div style={{ height: ROW_H, display: "flex", alignItems: "center", gap: 30, padding: "0 50px", position: "relative" }}>
      <div style={{ position: "absolute", inset: "10px 26px", borderRadius: 30, background: `rgba(255,255,255,${isNew ? 0.07 * (1 - prog(t, 10, 50)) : 0})` }} />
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
          transform: `scale(${pop})`,
        }}
      >
        {row.name ? row.name[0] : "✉"}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          {row.name ? (
            <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, color: COL.text }}>{row.name}</span>
          ) : (
            <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 40, whiteSpace: "pre", color: COL.text, position: "relative" }}>
              {row.id.slice(0, Math.min(typed, row.id.length - 1))}
              {typed >= row.id.length && (
                <span style={{ color: glow > 0 ? c : COL.text, textShadow: glow > 0 ? `0 0 ${10 + 30 * glow}px ${c}, 0 0 3px ${c}` : undefined, position: "relative", display: "inline-block" }}>
                  {cat}
                  {ping > 0 && ping < 1 && (
                    <span style={{ position: "absolute", left: "50%", top: "50%", width: 30, height: 30, marginLeft: -15, marginTop: -15, borderRadius: 15, border: `3px solid ${c}`, transform: `scale(${1 + 4 * ping})`, opacity: 1 - ping }} />
                  )}
                </span>
              )}
            </span>
          )}
          <span style={{ fontFamily: SANS, fontSize: 27, color: COL.sub }}>{row.time}</span>
        </div>
        <div style={{ fontFamily: SANS, fontSize: 31, color: COL.sub, marginTop: 8, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", opacity: isNew ? prog(t, 8, 18) : 1, transform: `translateX(${isNew ? (1 - prog(t, 8, 20, easeOut)) * 30 : 0}px)` }}>
          {row.text}
        </div>
      </div>
    </div>
  );
};

export const InboxPanel: React.FC<{ g: number }> = ({ g }) => {
  const l = g - C.inbox.start;
  const chrome = prog(l, 2, 15);
  const ordered = [...NEW].sort((a, b) => b.at - a.at);
  let y = LIST_TOP;
  const placed: { row: Row; y: number; a: number }[] = [];
  for (const r of ordered) {
    const a = r.at <= 150 ? 1 : spring({ frame: g - r.at, fps: 30, config: { damping: 16, stiffness: 150 } });
    placed.push({ row: r, y, a });
    y += ROW_H * a;
  }
  OLD.forEach((r) => {
    placed.push({ row: r, y, a: 1 });
    y += ROW_H;
  });
  const sweepY = kf(g, [
    [C.inbox.sweep, LIST_TOP - 60],
    [C.inbox.sweep + 60, LIST_TOP + 4 * ROW_H + 60],
  ]);
  const sweepOn = prog(g, C.inbox.sweep, C.inbox.sweep + 6) * (1 - prog(g, C.inbox.sweep + 56, C.inbox.sweep + 66));
  const cap = prog(g, C.inbox.capsule, C.inbox.capsule + 20);
  return (
    <div style={{ width: 1080, height: 1920, position: "relative", overflow: "hidden", borderRadius: 70, background: "linear-gradient(180deg,#0B0E16,#07090F)", boxShadow: "0 0 0 2px rgba(255,255,255,0.06), 0 80px 160px rgba(0,0,0,.8)" }}>
      <div style={{ opacity: chrome }}>
        <div style={{ position: "absolute", top: 40, left: 60, right: 60, display: "flex", justifyContent: "space-between", fontFamily: SANS, fontSize: 30, color: COL.text }}>
          <span style={{ fontWeight: 600 }}>11:42</span>
          <span>●●●● 5G ▮</span>
        </div>
        <div style={{ position: "absolute", top: 150, left: 60, fontFamily: DISPLAY, fontWeight: 800, fontSize: 76, color: COL.text }}>Messages</div>
        <div style={{ position: "absolute", top: 272, left: 50, right: 50, height: 88, borderRadius: 44, background: "#161A23", fontFamily: SANS, fontSize: 32, color: "#6E7584", display: "flex", alignItems: "center", paddingLeft: 40 }}>
          Search messages
        </div>
      </div>
      {placed.map(({ row, y: ry, a }, i) => {
        const t = g - row.at;
        const isNew = !row.name;
        const arrive = isNew ? prog(t, 12, 22) : 0;
        const swept = isNew && sweepY > ry + 60 ? sweepOn : 0;
        const glow = isNew ? Math.min(1, 0.6 * arrive + 0.5 * swept + 0.4 * cap) : 0;
        const ping = isNew ? clamp01((t - 15) / 18) : 0;
        const vis = row.id === BANK ? (g >= 152 ? 1 : 0) : 1;
        return (
          <div key={i} style={{ position: "absolute", top: ry, left: 0, right: 0, opacity: (row.name ? 0.7 * chrome : a) * vis, transform: `translateY(${(1 - a) * -50}px)` }}>
            <InboxRow2 row={row} t={row.id === BANK ? 60 : t} glow={glow} ping={row.id === BANK ? 0 : ping} />
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: sweepY - 70, height: 140, background: "linear-gradient(180deg, transparent, rgba(150,200,255,0.10), transparent)", opacity: sweepOn }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: sweepY, height: 3, background: "linear-gradient(90deg, transparent, #A9D4FF, transparent)", boxShadow: "0 0 26px 6px rgba(140,190,255,.45)", opacity: sweepOn }} />
      {/* capsule around the suffix column */}
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <rect x={SUFFIX_X - 34} y={LIST_TOP + 22} width={68} height={4 * ROW_H - 44} rx={34} fill="none" stroke="#FFFFFF" strokeWidth={4} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cap} style={{ filter: "drop-shadow(0 0 10px rgba(255,255,255,.8))" }} />
      </svg>
      <div style={{ position: "absolute", top: LIST_TOP - 62, left: 184, fontFamily: MONO, fontSize: 27, letterSpacing: "0.3em", color: "#A9D4FF", opacity: prog(g, C.inbox.capsule - 10, C.inbox.capsule + 4) }}>
        SENDER ID ↓
      </div>
    </div>
  );
};

export const InboxScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + C.inbox.start;
  const cam = inboxCam(g);
  const env = prog(f, 0, 15);
  return (
    <AbsoluteFill style={{ background: "#05070C", opacity: env }}>
      <Stage cam={cam}>
        {/* deep background bokeh in category colours */}
        {(["G", "P", "S", "T"] as const).map((c, i) => (
          <Obj key={c} x={[-700, 650, -500, 800][i]} y={[-900, -500, 700, 1100][i]} z={-1400}>
            <div style={{ position: "absolute", left: -500, top: -500, width: 1000, height: 1000, borderRadius: "50%", background: `radial-gradient(circle, ${COL[c]}2A, transparent 65%)`, opacity: env }} />
          </Obj>
        ))}
        <Obj s={PANEL_S}>
          <div style={{ position: "absolute", left: -540, top: -960 }}>
            <InboxPanel g={g} />
          </div>
        </Obj>
      </Stage>
    </AbsoluteFill>
  );
};

