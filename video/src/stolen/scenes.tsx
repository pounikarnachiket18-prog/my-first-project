/**
 * Scenes for "Phone chori ho gaya?". Each scene gets `t`: seconds since its
 * beat started. Visual hits are cued to the narration with lcue(beat, word).
 */
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { getLength, getPointAtLength } from "@remotion/paths";
import { DIM, FONT, OK, RED, RED_DEEP, STROKE, clamp, easeIn, easeInOut, easeOut, lcue, lerp, pop, ramp, rise, win } from "./lib";
import {
  BookmarkIcon,
  Card,
  Check,
  Cross,
  DbIcon,
  GlowPath,
  Label,
  LaptopIcon,
  LockIcon,
  Phone,
  Rings,
  SendIcon,
  ShieldIcon,
  SimCard,
  StatusBar,
  TowerIcon,
} from "./ui";

type SP = { t: number };

/* ------------------------------------------------------------ shared bits */
const Wallpaper: React.FC<{ w: number; dim?: number }> = ({ w, dim = 0 }) => {
  const s = w / 420;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 30% 25%, #ff4d57 0%, ${RED_DEEP} 35%, #3a0207 70%, #120103 100%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 80% 85%, rgba(255,140,120,0.35) 0%, rgba(0,0,0,0) 45%)" }} />
      <StatusBar w={w} />
      <div style={{ position: "absolute", top: 120 * s, width: "100%", textAlign: "center", color: "#fff", fontFamily: FONT.sans }}>
        <div style={{ fontSize: 20 * s, fontWeight: 600, opacity: 0.85 }}>Saturday, 5 December</div>
        <div style={{ fontSize: 108 * s, fontWeight: 700, letterSpacing: -3, lineHeight: 1 }}>9:41</div>
      </div>
      <AbsoluteFill style={{ background: "#000", opacity: dim }} />
    </AbsoluteFill>
  );
};

const IconDisc: React.FC<{ x: number; y: number; size: number; s: number; color?: string; fill?: string; children: React.ReactNode }> = ({ x, y, size, s, color = RED, fill = "rgba(255,45,58,0.14)", children }) => (
  <div
    style={{
      position: "absolute",
      left: x - size / 2,
      top: y - size / 2,
      width: size,
      height: size,
      borderRadius: "50%",
      background: fill,
      border: `2.5px solid ${color}`,
      boxShadow: `0 0 ${40 * clamp(s)}px ${color}77`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      transform: `scale(${Math.max(0, s)})`,
    }}
  >
    {children}
  </div>
);

const Stamp: React.FC<{ x: number; y: number; s: number; text: string; rot?: number; size?: number }> = ({ x, y, s, text, rot = -8, size = 64 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${lerp(1.6, 1, clamp(s))})`,
      opacity: clamp(s * 2),
      border: `5px solid ${RED}`,
      borderRadius: 14,
      padding: "6px 22px",
      fontFamily: FONT.mono,
      fontWeight: 800,
      fontSize: size,
      letterSpacing: 6,
      color: RED,
      background: "rgba(10,0,0,0.55)",
      boxShadow: `0 0 30px ${RED}66`,
      whiteSpace: "nowrap",
    }}
  >
    {text}
  </div>
);

const typed = (str: string, t: number, at: number, dur: number) => str.slice(0, Math.round(clamp((t - at) / dur) * str.length));

/* =================================================================== HOOK */
export const HookScene: React.FC<SP> = ({ t }) => {
  const grab = lcue("hook", "chori") + 0.05;
  const u = clamp((t - grab) / 0.32);
  const gone = easeIn(u);
  const after = t - grab - 0.25;
  const rest = 1 - Math.sin(t * 2.2) * 0.015;
  return (
    <AbsoluteFill>
      {/* spotlight on the table */}
      <div style={{ position: "absolute", left: 140, top: 560, width: 800, height: 800, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,255,255,0.09) 0%, rgba(255,255,255,0) 65%)" }} />
      {/* empty slot where the phone was */}
      <div
        style={{
          position: "absolute",
          left: 540 - 200,
          top: 930 - 412,
          width: 400,
          height: 824,
          borderRadius: 60,
          border: `4px dashed ${RED}`,
          transform: "rotate(-8deg)",
          opacity: clamp(after / 0.2) * (0.55 + 0.45 * Math.abs(Math.sin(after * 6))),
          boxShadow: `0 0 40px ${RED}33 inset`,
        }}
      />
      <Rings x={540} y={930} t={t} at={grab + 0.3} n={3} size={760} period={1.1} stroke={3} />
      {after > 0 ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 900, textAlign: "center", opacity: rise(after, 0.15, 0.3) }}>
          <div style={{ fontFamily: FONT.mono, fontWeight: 800, fontSize: 46, letterSpacing: 10, color: RED, textShadow: `0 0 24px ${RED}` }}>PHONE MISSING</div>
          <div style={{ fontFamily: FONT.mono, fontSize: 24, letterSpacing: 4, color: DIM, marginTop: 12 }}>LAST SEEN · 2 SEC AGO</div>
        </div>
      ) : null}
      {/* streak */}
      {u > 0 && u < 1 ? (
        <div style={{ position: "absolute", left: 300, top: 900, width: 900 * u, height: 70, background: `linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.25) 100%)`, filter: "blur(10px)" }} />
      ) : null}
      <Phone x={540 + gone * 1100} y={930 - gone * 120} w={400} rot={-8 + gone * 35} scale={rest} blur={gone * 18} opacity={1 - clamp((u - 0.85) / 0.15)}>
        <Wallpaper w={400} />
      </Phone>
    </AbsoluteFill>
  );
};

/* ================================================================== BRICK */
export const BrickScene: React.FC<SP> = ({ t }) => {
  const steps = lcue("brick", "3 steps") - 0.05;
  const up = lcue("brick", "chor") - 0.1;
  const dab = lcue("brick", "dabba") - 0.05;
  const mv = ramp(t, up, up + 0.6);
  const ph = rise(t, up + 0.1, 0.7);
  const dead = clamp((t - dab) / 0.15);
  const glitch = t > dab && t < dab + 0.3 ? Math.sin(t * 90) * 12 : 0;
  return (
    <AbsoluteFill>
      {[1, 2, 3].map((n, i) => {
        const s = pop(t, steps + i * 0.12, 1.1);
        const x0 = 540 + (i - 1) * 210;
        const x1 = 540 + (i - 1) * 150;
        return (
          <div
            key={n}
            style={{
              position: "absolute",
              left: lerp(x0, x1, mv) - 85,
              top: lerp(840, 470, mv),
              width: 170,
              height: 200,
              borderRadius: 30,
              background: "rgba(24,24,28,0.95)",
              border: `2px solid ${STROKE}`,
              transform: `scale(${Math.max(0, s) * lerp(1, 0.62, mv)})`,
              transformOrigin: "50% 0%",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              boxShadow: "0 20px 50px rgba(0,0,0,0.5)",
            }}
          >
            <div style={{ fontFamily: FONT.mono, fontSize: 22, letterSpacing: 5, color: DIM }}>STEP</div>
            <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 104, color: "#fff", lineHeight: 1 }}>{n}</div>
          </div>
        );
      })}
      <div style={{ transform: `translateX(${glitch}px)`, position: "absolute", inset: 0 }}>
        <Phone x={540} y={lerp(1500, 1060, ph)} w={330} opacity={ph} rot={lerp(6, 0, ph)} glow={dead * 0.6}>
          <div style={{ position: "absolute", inset: 0, filter: `grayscale(${dead})` }}>
            <Wallpaper w={330} dim={dead * 0.7} />
          </div>
          {dead > 0 ? (
            <svg viewBox="0 0 100 200" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: dead }}>
              <path d="M62 70 L40 95 L52 104 L28 140 M40 95 L18 88 M52 104 L80 126 L74 160 M62 70 L76 52 L92 58" stroke="rgba(255,255,255,0.7)" strokeWidth="0.8" fill="none" />
            </svg>
          ) : null}
        </Phone>
      </div>
      {t > dab ? <Stamp x={540} y={1090} s={pop(t, dab + 0.05, 1.3)} text="DABBA" size={84} /> : null}
    </AbsoluteFill>
  );
};

/* ===================================================================== S1 */
const Chip: React.FC<{ x: number; y: number; s: number; text: string }> = ({ x, y, s, text }) => (
  <div
    style={{
      position: "absolute",
      left: x - 105,
      top: y - 46,
      width: 210,
      height: 92,
      borderRadius: 24,
      background: "rgba(24,24,28,0.96)",
      border: `2px solid ${STROKE}`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      gap: 12,
      transform: `scale(${Math.max(0, s)})`,
      fontFamily: FONT.sans,
      fontWeight: 800,
      fontSize: 38,
      color: "#fff",
      boxShadow: "0 16px 40px rgba(0,0,0,0.5)",
    }}
  >
    <span style={{ width: 34, height: 34, borderRadius: "50%", background: OK, display: "inline-flex", alignItems: "center", justifyContent: "center", transform: `scale(${clamp(s)})` }}>
      <Check size={24} color="#06210f" sw={3.4} />
    </span>
    {text}
  </div>
);

export const SimScene: React.FC<SP> = ({ t }) => {
  const enter = pop(t, 0.0, 1.2);
  const blk = lcue("s1", "SIM block");
  const nw = lcue("s1", "nayi SIM") - 0.1;
  const b = clamp((t - blk) / 0.25);
  const mv = ramp(t, nw, nw + 0.6);
  const ns = rise(t, nw + 0.05, 0.6);
  const chipT = [lcue("s1", "OTP"), lcue("s1", "UPI"), lcue("s1", "bank")];
  const chipX = [250, 540, 830];
  const simBottom = 870 + 175;
  return (
    <AbsoluteFill>
      {/* old (blocked) SIM */}
      <SimCard x={lerp(540, 250, mv)} y={lerp(900, 860, mv)} w={270} scale={Math.max(0, enter) * lerp(1, 0.7, mv)} opacity={lerp(1, 0.55, mv)} tint={b > 0 ? "#4a0610" : "#1b1b20"}>
        {b > 0 ? (
          <>
            <IconDisc x={135} y={-10} size={110} s={pop(t, blk, 1.4)} fill="rgba(40,0,4,0.9)">
              <LockIcon size={58} color={RED} sw={2.2} />
            </IconDisc>
            <div style={{ position: "absolute", left: 0, right: 0, bottom: 28, textAlign: "center", fontFamily: FONT.mono, fontWeight: 800, fontSize: 28, letterSpacing: 5, color: RED, opacity: b }}>BLOCKED</div>
          </>
        ) : null}
      </SimCard>
      {/* new SIM, same number */}
      {t > nw ? (
        <SimCard x={lerp(1250, 700, ns)} y={870} w={270} rot={lerp(14, 0, ns)} tint="#26262c">
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 26, textAlign: "center", fontFamily: FONT.mono, fontWeight: 800, fontSize: 22, letterSpacing: 3, color: "#fff" }}>SAME NUMBER</div>
          <div style={{ position: "absolute", left: 22, top: 22, fontFamily: FONT.mono, fontWeight: 800, fontSize: 24, letterSpacing: 3, color: OK }}>NEW</div>
        </SimCard>
      ) : null}
      {chipT.map((ct, i) => (
        <React.Fragment key={i}>
          <GlowPath d={`M 700 ${simBottom} C 700 ${simBottom + 80}, ${chipX[i]} ${1130}, ${chipX[i]} ${1205}`} p={(t - ct + 0.35) / 0.4} width={4} color="#ffffff" />
          <Chip x={chipX[i]} y={1255} s={pop(t, ct, 1.3)} text={["OTP", "UPI", "BANK"][i]} />
        </React.Fragment>
      ))}
    </AbsoluteFill>
  );
};

/* ===================================================================== S2 */
export const PoliceScene: React.FC<SP> = ({ t }) => {
  const pol = lcue("s2", "Police") - 0.1;
  const onl = lcue("s2", "online");
  const num = lcue("s2", "Complaint number") - 0.1;
  const card = rise(t, pol + 0.1, 0.55);
  const rows = ["NAAM", "PHONE MODEL", "IMEI", "KAB / KAHAN"];
  const box = pop(t, num, 1.2);
  return (
    <AbsoluteFill>
      <IconDisc x={540} y={540} size={140} s={pop(t, pol, 1.2)}>
        <ShieldIcon size={78} color="#fff" />
      </IconDisc>
      <Card style={{ left: 200, top: lerp(740, 660, card), width: 680, height: 700, opacity: card, padding: 44, boxSizing: "border-box" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 40, color: "#fff" }}>Police Complaint</div>
          <div
            style={{
              fontFamily: FONT.mono,
              fontWeight: 800,
              fontSize: 22,
              letterSpacing: 3,
              color: "#fff",
              background: RED,
              borderRadius: 20,
              padding: "6px 14px",
              transform: `scale(${Math.max(0, pop(t, onl, 1.4))})`,
            }}
          >
            ONLINE
          </div>
        </div>
        <div style={{ height: 2, background: STROKE, margin: "24px 0 30px" }} />
        {rows.map((r, i) => {
          const f = rise(t, pol + 0.45 + i * 0.28, 0.45);
          return (
            <div key={r} style={{ marginBottom: 26 }}>
              <Label style={{ fontSize: 19 }}>{r}</Label>
              <div style={{ marginTop: 10, height: 18, borderRadius: 9, background: "rgba(255,255,255,0.07)", overflow: "hidden" }}>
                <div style={{ width: `${f * [62, 48, 80, 55][i]}%`, height: "100%", borderRadius: 9, background: "rgba(255,255,255,0.55)" }} />
              </div>
            </div>
          );
        })}
      </Card>
      <div
        style={{
          position: "absolute",
          left: 170,
          top: 1205,
          width: 740,
          height: 150,
          borderRadius: 26,
          border: `3px solid ${RED}`,
          background: "rgba(40,4,8,0.94)",
          boxShadow: `0 0 50px ${RED}55`,
          transform: `scale(${Math.max(0, box)})`,
          display: "flex",
          alignItems: "center",
          padding: "0 36px",
          boxSizing: "border-box",
          gap: 26,
        }}
      >
        <BookmarkIcon size={56} color={RED} />
        <div>
          <Label style={{ color: "rgba(255,200,200,0.8)" }}>COMPLAINT NO.</Label>
          <div style={{ fontFamily: FONT.mono, fontWeight: 800, fontSize: 50, color: "#fff", letterSpacing: 2 }}>{typed("2026/048251", t, num + 0.2, 0.7) || " "}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ===================================================================== S3 */
const PW = 430; // phone width
const SW = PW * (1 - 0.064); // screen width

const Field: React.FC<{ label: string; value: string; active?: boolean }> = ({ label, value, active }) => (
  <div style={{ marginBottom: 18 }}>
    <div style={{ fontFamily: FONT.sans, fontSize: 15, fontWeight: 700, color: "#555" }}>{label}</div>
    <div
      style={{
        marginTop: 6,
        height: 46,
        borderRadius: 10,
        border: `2px solid ${active ? RED : "#d8d8de"}`,
        background: "#fff",
        display: "flex",
        alignItems: "center",
        padding: "0 12px",
        fontFamily: FONT.mono,
        fontSize: 17,
        fontWeight: 600,
        color: "#111",
      }}
    >
      {value}
      {active ? <span style={{ width: 2, height: 22, background: RED, marginLeft: 2 }} /> : null}
    </div>
  </div>
);

const PortalScreen: React.FC<{ t: number; t0: number }> = ({ t, t0 }) => {
  const url = typed("sancharsaathi.gov.in", t, t0 + 0.1, 0.8);
  const tapBlock = lcue("s3", "Block Lost") + 0.25;
  const form = ramp(t, tapBlock + 0.3, tapBlock + 0.75);
  const imeiT = lcue("s3", "IMEI");
  const compT = lcue("s3", "complaint");
  const subT = lcue("s3", "submit") - 0.05;
  const done = rise(t, subT + 0.35, 0.4);
  const tiles = ["Block Your Lost/Stolen Mobile", "Know Mobile Connections in Your Name", "Know Genuineness of Your Mobile"];
  return (
    <AbsoluteFill style={{ background: "#f3f3f6" }}>
      <StatusBar w={PW} dark />
      {/* url bar */}
      <div style={{ position: "absolute", top: 56, left: 18, right: 18, height: 44, borderRadius: 22, background: "#e4e4ea", display: "flex", alignItems: "center", padding: "0 18px", fontFamily: FONT.sans, fontSize: 17, color: "#222", fontWeight: 600, gap: 8 }}>
        <LockIcon size={16} color="#444" sw={2.4} />
        {url}
        {t < tapBlock ? <span style={{ width: 2, height: 20, background: "#222", opacity: Math.round(t * 2) % 2 }} /> : null}
      </div>
      {/* page 1: services */}
      <div style={{ position: "absolute", top: 120, left: 0, width: SW, padding: "0 22px", boxSizing: "border-box", transform: `translateX(${-form * SW}px)`, opacity: clamp((t - t0 - 0.8) / 0.3) }}>
        <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 32, color: "#111" }}>Sanchar Saathi</div>
        <div style={{ fontFamily: FONT.sans, fontSize: 16, color: "#666", marginTop: 4 }}>Citizen centric services</div>
        {tiles.map((x, i) => {
          const hit = i === 0 && t > tapBlock;
          return (
            <div
              key={x}
              style={{
                marginTop: 18,
                padding: "20px 18px",
                borderRadius: 16,
                background: "#fff",
                border: `2.5px solid ${hit ? RED : "#e2e2e8"}`,
                boxShadow: hit ? `0 0 24px ${RED}44` : "0 4px 14px rgba(0,0,0,0.06)",
                fontFamily: FONT.sans,
                fontWeight: 700,
                fontSize: 19,
                color: "#111",
                display: "flex",
                alignItems: "center",
                gap: 14,
              }}
            >
              <span style={{ width: 40, height: 40, borderRadius: 12, background: i === 0 ? RED : "#d9d9e0", flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
                {i === 0 ? <LockIcon size={24} color="#fff" sw={2.4} /> : null}
              </span>
              {x}
            </div>
          );
        })}
      </div>
      <Rings x={SW / 2} y={120 + 90 + 52} t={t} at={tapBlock} color={RED} size={120} />
      {/* page 2: form */}
      <div style={{ position: "absolute", top: 120, left: SW, width: SW, padding: "0 22px", boxSizing: "border-box", transform: `translateX(${-form * SW}px)` }}>
        <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 25, color: "#111", marginBottom: 20 }}>Block Lost/Stolen Mobile</div>
        <Field label="IMEI 1" value={typed("352099114827164", t, imeiT, 0.8)} active={t > imeiT && t < compT} />
        <Field label="Complaint No." value={typed("2026/048251", t, compT, 0.7)} active={t > compT && t < subT} />
        <Field label="Police Station" value={t > compT + 0.4 ? "Cyber Police Stn." : ""} />
        <div
          style={{
            marginTop: 26,
            height: 58,
            borderRadius: 14,
            background: RED,
            color: "#fff",
            fontFamily: FONT.sans,
            fontWeight: 800,
            fontSize: 22,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            transform: `scale(${t > subT && t < subT + 0.2 ? 0.95 : 1})`,
            boxShadow: `0 8px 24px ${RED}55`,
          }}
        >
          Submit
        </div>
      </div>
      <Rings x={SW / 2} y={120 + 45 + 3 * 92 + 26 + 29} t={t} at={subT} color={RED} size={130} />
      {/* success */}
      {done > 0 ? (
        <AbsoluteFill style={{ background: `rgba(10,10,12,${0.82 * done})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ width: 120, height: 120, borderRadius: "50%", background: OK, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${Math.max(0, pop(t, subT + 0.35, 1.2))})`, boxShadow: `0 0 50px ${OK}88` }}>
            <Check size={78} color="#06210f" sw={3.2} />
          </div>
          <div style={{ opacity: done, textAlign: "center", marginTop: 26 }}>
            <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: "#fff" }}>Request registered</div>
            <div style={{ fontFamily: FONT.mono, fontSize: 18, color: DIM, marginTop: 8, letterSpacing: 2 }}>REQUEST ID · 7420 1193</div>
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const PortalScene: React.FC<SP> = ({ t }) => {
  const three = lcue("s3", "three") - 0.1;
  const imp = lcue("s3", "important");
  const ph0 = lcue("s3", "Sanchar") - 0.35;
  const out = ramp(t, ph0 - 0.1, ph0 + 0.35);
  const tile = pop(t, three, 1.1) * (1 - out);
  const ph = rise(t, ph0, 0.6);
  return (
    <AbsoluteFill>
      {out < 1 ? (
        <>
          <Rings x={540} y={900} t={t} at={imp} n={2} size={520} period={0.8} />
          <div
            style={{
              position: "absolute",
              left: 540 - 130,
              top: 900 - 150,
              width: 260,
              height: 300,
              borderRadius: 40,
              background: "rgba(40,4,8,0.96)",
              border: `3px solid ${RED}`,
              boxShadow: `0 0 70px ${RED}77`,
              transform: `scale(${Math.max(0, tile)})`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <div style={{ fontFamily: FONT.mono, fontSize: 28, letterSpacing: 7, color: "rgba(255,210,210,0.85)" }}>STEP</div>
            <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 170, color: "#fff", lineHeight: 1 }}>3</div>
          </div>
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 1110,
              display: "flex",
              justifyContent: "center",
              opacity: 1 - out,
              transform: `scale(${Math.max(0, pop(t, imp, 1.3))})`,
            }}
          >
            <div style={{ fontFamily: FONT.mono, fontWeight: 800, fontSize: 34, letterSpacing: 6, color: "#fff", background: RED, borderRadius: 40, padding: "12px 30px", boxShadow: `0 0 40px ${RED}88` }}>SABSE IMPORTANT</div>
          </div>
        </>
      ) : null}
      {t > ph0 ? (
        <Phone x={540} y={lerp(1700, 935, ph)} w={PW} opacity={ph}>
          <PortalScreen t={t} t0={ph0 + 0.3} />
        </Phone>
      ) : null}
    </AbsoluteFill>
  );
};

/* ================================================================= INSIDE */
const Node: React.FC<{ x: number; y: number; s: number; on?: number; label?: string; size?: number; children: React.ReactNode }> = ({ x, y, s, on = 0, label, size = 120, children }) => (
  <>
    <div
      style={{
        position: "absolute",
        left: x - size / 2,
        top: y - size / 2,
        width: size,
        height: size,
        borderRadius: size * 0.3,
        background: on > 0 ? `rgba(${lerp(24, 60, on)},${lerp(24, 6, on)},${lerp(28, 10, on)},0.96)` : "rgba(24,24,28,0.96)",
        border: `2.5px solid ${on > 0.5 ? RED : STROKE}`,
        boxShadow: `0 0 ${50 * on}px ${RED}77, 0 16px 40px rgba(0,0,0,0.5)`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        transform: `scale(${Math.max(0, s)})`,
      }}
    >
      {children}
    </div>
    {label ? (
      <div style={{ position: "absolute", left: x - 200, width: 400, top: y + size / 2 + 12, textAlign: "center", opacity: clamp(s), fontFamily: FONT.mono, fontSize: 20, fontWeight: 700, letterSpacing: 3, color: on > 0.5 ? "#fff" : DIM }}>
        {label}
      </div>
    ) : null}
  </>
);

export const InsideScene: React.FC<SP> = ({ t }) => {
  const wipe = clamp(t / 0.5);
  const cl = lcue("inside", "central list") - 0.45;
  const hn = lcue("inside", "har network") - 0.2;
  const sim = lcue("inside", "SIM") - 0.2;
  const nn = lcue("inside", "network nahi") - 0.1;
  const L = { x: 540, y: 500 };
  const D = { x: 540, y: 730 };
  const TX = [180, 420, 660, 900];
  const TY = 960;
  const P = { x: 540, y: 1250 };
  const p1 = (t - cl) / 0.7;
  const dbRow = rise(t, cl + 0.7, 0.3);
  const ph = rise(t, sim - 0.5, 0.4);
  const ins = ramp(t, sim, sim + 0.5);
  const fail = clamp((t - nn) / 0.3);
  return (
    <AbsoluteFill>
      {/* entry wipe */}
      {wipe < 1 ? <div style={{ position: "absolute", left: 540 - 1200 * wipe, top: 960 - 1200 * wipe, width: 2400 * wipe, height: 2400 * wipe, borderRadius: "50%", border: `6px solid ${RED}`, opacity: 1 - wipe, boxShadow: `0 0 60px ${RED}` }} /> : null}
      <GlowPath d={`M ${L.x} ${L.y + 65} L ${D.x} ${D.y - 70}`} p={p1} />
      {TX.map((x, i) => (
        <GlowPath key={i} d={`M ${D.x} ${D.y + 70} C ${D.x} ${D.y + 160}, ${x} ${TY - 150}, ${x} ${TY - 60}`} p={(t - hn - i * 0.12) / 0.55} />
      ))}
      {TX.map((x, i) => (
        <GlowPath key={`p${i}`} d={`M ${x} ${TY + 90} C ${x} ${TY + 170}, ${P.x} ${P.y - 190}, ${P.x} ${P.y - 115}`} p={(t - sim - 0.35 - i * 0.06) / 0.4} color="rgba(255,255,255,0.6)" width={3} spark={false} opacity={1 - fail * 0.7} />
      ))}
      {fail > 0
        ? TX.map((x, i) => {
            const d = `M ${x} ${TY + 90} C ${x} ${TY + 170}, ${P.x} ${P.y - 190}, ${P.x} ${P.y - 115}`;
            const m = getPointAtLength(d, getLength(d) * 0.45);
            return (
              <div key={`x${i}`} style={{ position: "absolute", left: m.x - 24, top: m.y - 24, transform: `scale(${Math.max(0, pop(t, nn + i * 0.06, 1.4))})` }}>
                <Cross size={48} sw={3.4} />
              </div>
            );
          })
        : null}
      <Node x={L.x} y={L.y} s={pop(t, 0.15, 1.1)} label="SANCHAR SAATHI" on={clamp(p1)}>
        <LaptopIcon size={64} />
      </Node>
      <Node x={D.x} y={D.y} s={pop(t, cl + 0.4, 1.1)} on={dbRow} size={130}>
        <DbIcon size={66} />
      </Node>
      {/* blocklist card next to the database */}
      <Card style={{ left: D.x + 95, top: D.y - 92, width: 330, padding: "16px 18px", opacity: rise(t, cl + 0.5, 0.35), borderRadius: 20 }}>
        <Label style={{ fontSize: 16 }}>CENTRAL IMEI LIST</Label>
        {[0, 1, 2].map((r) => (
          <div key={r} style={{ height: 12, borderRadius: 6, background: "rgba(255,255,255,0.12)", marginTop: 12, width: `${[88, 70, 80][r]}%` }} />
        ))}
        <div style={{ marginTop: 12, padding: "6px 10px", borderRadius: 8, background: `rgba(255,45,58,${0.2 * dbRow})`, border: `1.5px solid ${dbRow > 0 ? RED : "transparent"}`, fontFamily: FONT.mono, fontSize: 17, fontWeight: 700, color: "#fff", opacity: dbRow, display: "flex", justifyContent: "space-between" }}>
          <span>3520…7164</span>
          <span style={{ color: RED }}>BLOCKED</span>
        </div>
      </Card>
      {/* IMEI token travelling down the first path */}
      {p1 > 0 && p1 < 1 ? (
        <div style={{ position: "absolute", left: L.x - 80, top: lerp(L.y + 60, D.y - 80, easeInOut(p1)) - 22, width: 160, height: 44, borderRadius: 22, background: RED, color: "#fff", fontFamily: FONT.mono, fontWeight: 800, fontSize: 22, letterSpacing: 3, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: `0 0 30px ${RED}` }}>IMEI</div>
      ) : null}
      {TX.map((x, i) => {
        const on = clamp((t - hn - i * 0.12 - 0.5) / 0.25);
        return (
          <Node key={i} x={x} y={TY} s={pop(t, hn + i * 0.1 - 0.2, 1.2)} on={on} size={110}>
            <TowerIcon size={58} color={on > 0.5 ? "#fff" : "rgba(255,255,255,0.8)"} />
          </Node>
        );
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: TY + 68, textAlign: "center", fontFamily: FONT.mono, fontSize: 20, fontWeight: 700, letterSpacing: 3, color: DIM, opacity: rise(t, hn + 0.5, 0.3) }}>
        HAR NETWORK · IMEI BLOCKED
      </div>
      {/* the stolen phone + a new SIM */}
      <Phone x={P.x} y={P.y + (1 - ph) * 80} w={180} opacity={ph} glow={fail * 0.8}>
        <AbsoluteFill style={{ background: "#141418" }}>
          <StatusBar w={180} signal={fail < 0.5} />
          {fail > 0 ? (
            <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center", opacity: fail }}>
              <div style={{ display: "flex", justifyContent: "center" }}>
                <Cross size={56} sw={3} />
              </div>
              <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 19, color: "#fff", marginTop: 6 }}>No service</div>
            </div>
          ) : null}
        </AbsoluteFill>
      </Phone>
      {t > sim - 0.1 && ins < 1 ? <SimCard x={lerp(860, 640, ins)} y={P.y + 40} w={70} opacity={1 - clamp((ins - 0.85) / 0.15)} tint="#26262c" /> : null}
    </AbsoluteFill>
  );
};

/* ================================================================== TRACE */
export const TraceScene: React.FC<SP> = ({ t }) => {
  const use = lcue("trace", "chalaaye") - 0.15;
  const pol = lcue("trace", "police") - 0.35;
  const A = { x: 290, y: 930 };
  const C = { x: 760, y: 740 };
  const S = { x: 760, y: 1190 };
  return (
    <AbsoluteFill>
      <Phone x={A.x} y={A.y} w={300} scale={Math.max(0, pop(t, 0, 1.2))}>
        <AbsoluteFill style={{ background: "#141418" }}>
          <StatusBar w={300} signal={false} />
          <div style={{ position: "absolute", top: 230, width: "100%", textAlign: "center", fontFamily: FONT.sans, fontWeight: 800, fontSize: 26, color: "#fff" }}>
            New SIM
            <div style={{ fontFamily: FONT.mono, fontSize: 16, color: DIM, marginTop: 8, letterSpacing: 2 }}>INSERTED</div>
          </div>
        </AbsoluteFill>
      </Phone>
      <Rings x={A.x} y={A.y} t={t} at={use} n={3} size={520} period={1} stroke={3} />
      <GlowPath d={`M ${A.x + 150} ${A.y - 80} C ${A.x + 250} ${A.y - 160}, ${C.x - 200} ${C.y}, ${C.x - 170} ${C.y}`} p={(t - use - 0.2) / 0.5} />
      <Card style={{ left: C.x - 170, top: C.y - 95, width: 340, padding: "22px 24px", borderRadius: 24, border: `2px solid ${RED}`, transform: `scale(${Math.max(0, pop(t, use + 0.6, 1.2))})`, transformOrigin: "0% 50%" }}>
        <Label style={{ color: RED, fontWeight: 800 }}>ALERT</Label>
        <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 27, color: "#fff", marginTop: 8 }}>Blocked IMEI in use</div>
        <div style={{ fontFamily: FONT.mono, fontSize: 19, color: DIM, marginTop: 8 }}>New SIM: 98XXX XXXXX</div>
      </Card>
      <GlowPath d={`M ${C.x} ${C.y + 100} L ${S.x} ${S.y - 85}`} p={(t - pol) / 0.4} />
      <IconDisc x={S.x} y={S.y} size={160} s={pop(t, pol + 0.35, 1.2)}>
        <ShieldIcon size={90} />
      </IconDisc>
      <Rings x={S.x} y={S.y} t={t} at={pol + 0.4} n={2} size={360} period={0.9} />
      <div style={{ position: "absolute", left: S.x - 150, width: 300, top: S.y + 98, textAlign: "center", fontFamily: FONT.mono, fontWeight: 800, fontSize: 30, letterSpacing: 8, color: "#fff", opacity: rise(t, pol + 0.5, 0.3) }}>POLICE</div>
    </AbsoluteFill>
  );
};

/* ================================================================ UNBLOCK */
export const UnblockScene: React.FC<SP> = ({ t }) => {
  const ub = lcue("unblock", "unblock") - 0.05;
  const on = clamp((t - ub) / 0.35);
  const ph = pop(t, 0, 1.1);
  return (
    <AbsoluteFill>
      <Phone x={540} y={880} w={340} scale={Math.max(0, ph)} glow={0}>
        <AbsoluteFill style={{ background: "#141418" }} />
        <AbsoluteFill style={{ opacity: on }}>
          <Wallpaper w={340} />
        </AbsoluteFill>
        <StatusBar w={340} signal={on > 0.5} />
        <div style={{ position: "absolute", top: 300, width: "100%", display: "flex", justifyContent: "center", opacity: 1 - on }}>
          <LockIcon size={110} color={RED} sw={1.8} open={on} />
        </div>
      </Phone>
      <Card style={{ left: 190, top: 1250, width: 700, height: 130, borderRadius: 30, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 36px", boxSizing: "border-box", opacity: rise(t, 0.2, 0.4) }}>
        <div>
          <Label>IMEI STATUS</Label>
          <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 44, color: on > 0.5 ? OK : RED, marginTop: 4 }}>{on > 0.5 ? "ACTIVE" : "BLOCKED"}</div>
        </div>
        <div style={{ width: 130, height: 70, borderRadius: 35, background: on > 0.5 ? OK : "rgba(255,45,58,0.35)", position: "relative", boxShadow: on > 0.5 ? `0 0 30px ${OK}88` : "none" }}>
          <div style={{ position: "absolute", top: 7, left: lerp(7, 67, easeOut(on)), width: 56, height: 56, borderRadius: "50%", background: "#fff" }} />
        </div>
      </Card>
    </AbsoluteFill>
  );
};

/* ==================================================================== TIP */
const KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"];
export const TipScene: React.FC<SP> = ({ t }) => {
  const k0 = lcue("tip", "*#06#") - 0.25;
  const seq = ["*", "#", "0", "6", "#"];
  const step = 0.2;
  const typedN = clamp(Math.floor((t - k0) / step) + 1, 0, 5);
  const pressed = t > k0 && t < k0 + step * 5 ? seq[Math.floor((t - k0) / step)] : null;
  const popT = k0 + step * 5 + 0.25;
  const modal = rise(t, popT, 0.35);
  const note = lcue("tip", "IMEI note") + 0.1;
  const flash = t > note && t < note + 0.35 ? 1 - (t - note) / 0.35 : 0;
  const first = lcue("tip", "sabse pehle") - 0.1;
  const ph = rise(t, 0, 0.45);
  return (
    <AbsoluteFill>
      <Phone x={540} y={lerp(1200, 930, ph)} w={PW} opacity={ph}>
        <AbsoluteFill style={{ background: "#0f0f12" }}>
          <StatusBar w={PW} />
          <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center", fontFamily: FONT.sans, fontWeight: 600, fontSize: 64, color: "#fff", letterSpacing: 6, height: 80 }}>{seq.slice(0, typedN).join("")}</div>
          <div style={{ position: "absolute", top: 290, left: 50, right: 50, display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "22px 30px" }}>
            {KEYS.map((k) => {
              const on = pressed === k;
              return (
                <div key={k} style={{ height: 88, borderRadius: 44, background: on ? RED : "rgba(255,255,255,0.1)", boxShadow: on ? `0 0 30px ${RED}` : "none", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT.sans, fontSize: 40, fontWeight: 600, color: "#fff" }}>
                  {k}
                </div>
              );
            })}
          </div>
          {modal > 0 ? (
            <AbsoluteFill style={{ background: `rgba(0,0,0,${0.6 * modal})`, display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: SW - 50, borderRadius: 26, background: "#1e1e23", border: `1.5px solid ${STROKE}`, padding: "28px 26px", boxSizing: "border-box", transform: `scale(${lerp(0.85, 1, modal)})`, opacity: modal }}>
                <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: "#fff", marginBottom: 18 }}>IMEI</div>
                {["IMEI 1", "IMEI 2"].map((l, i) => (
                  <div key={l} style={{ marginTop: 12, padding: "10px 12px", borderRadius: 12, border: `2px solid ${t > first ? RED : "transparent"}`, background: t > first ? "rgba(255,45,58,0.12)" : "transparent" }}>
                    <div style={{ fontFamily: FONT.mono, fontSize: 16, color: DIM, letterSpacing: 2 }}>{l}</div>
                    <div style={{ fontFamily: FONT.mono, fontSize: 25, fontWeight: 700, color: "#fff", marginTop: 4 }}>{["35 209911 482716 4", "35 209911 482717 2"][i]}</div>
                  </div>
                ))}
              </div>
            </AbsoluteFill>
          ) : null}
          <AbsoluteFill style={{ background: "#fff", opacity: flash * 0.85 }} />
        </AbsoluteFill>
      </Phone>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1420, display: "flex", justifyContent: "center", transform: `scale(${Math.max(0, pop(t, note + 0.15, 1.2))})` }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, fontFamily: FONT.mono, fontWeight: 800, fontSize: 30, letterSpacing: 4, color: "#fff", background: "rgba(24,24,28,0.96)", border: `2px solid ${OK}`, borderRadius: 40, padding: "12px 28px", boxShadow: `0 0 30px ${OK}55` }}>
          <Check size={34} color={OK} sw={3.2} /> SCREENSHOT SAVED
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ================================================================== OUTRO */
export const OutroScene: React.FC<SP> = ({ t }) => {
  const sv = lcue("outro", "Save") - 0.05;
  const fm = lcue("outro", "family") - 0.05;
  const end = lcue("outro", "JUST") - 0.35;
  const out = clamp((t - end) / 0.3);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <IconDisc x={360} y={880} size={200} s={pop(t, sv, 1.2)}>
          <BookmarkIcon size={96} />
        </IconDisc>
        <IconDisc x={720} y={880} size={200} s={pop(t, fm, 1.2)}>
          <SendIcon size={92} />
        </IconDisc>
        <div style={{ position: "absolute", left: 260, width: 200, top: 1000, textAlign: "center", fontFamily: FONT.mono, fontWeight: 800, fontSize: 30, letterSpacing: 6, color: "#fff", opacity: rise(t, sv + 0.1, 0.3) }}>SAVE</div>
        <div style={{ position: "absolute", left: 620, width: 200, top: 1000, textAlign: "center", fontFamily: FONT.mono, fontWeight: 800, fontSize: 30, letterSpacing: 6, color: "#fff", opacity: rise(t, fm + 0.1, 0.3) }}>SHARE</div>
      </AbsoluteFill>
      {t > end ? <LogoEnd u={t - end} /> : null}
    </AbsoluteFill>
  );
};

/** Red light streak → channel logo resolves out of a red glow. */
const LogoEnd: React.FC<{ u: number }> = ({ u }) => {
  const streak = easeInOut(clamp(u / 0.45));
  const streakFade = 1 - clamp((u - 0.45) / 0.45);
  const glow = clamp((u - 0.2) / 0.9);
  const logo = easeOut(clamp((u - 0.28) / 0.7));
  const tag = clamp((u - 0.95) / 0.45);
  const sweep = clamp((u - 0.75) / 0.7);
  const src = staticFile("jki/logo/justknowit-white.png");
  return (
    <AbsoluteFill style={{ background: "#000", opacity: clamp(u / 0.2) }}>
      <AbsoluteFill style={{ opacity: glow, background: `radial-gradient(ellipse 70% 38% at 50% 47%, ${RED_DEEP}cc 0%, ${RED_DEEP}44 38%, rgba(0,0,0,0) 72%)` }} />
      <div
        style={{
          position: "absolute",
          top: 905,
          left: 540 - 560 * streak,
          width: 1120 * streak,
          height: 6,
          opacity: streakFade,
          background: `linear-gradient(90deg, rgba(255,45,58,0) 0%, ${RED} 25%, #ffffff 50%, ${RED} 75%, rgba(255,45,58,0) 100%)`,
          boxShadow: `0 0 40px 10px ${RED}88`,
        }}
      />
      <div style={{ position: "absolute", left: 0, right: 0, top: 700, display: "flex", justifyContent: "center", opacity: logo, transform: `scale(${1.08 - 0.08 * logo})`, filter: `blur(${(1 - logo) * 14}px) drop-shadow(0 0 30px ${RED}66)` }}>
        <div style={{ position: "relative", width: 660 }}>
          <Img src={src} style={{ width: 660, display: "block" }} />
          <div
            style={{
              position: "absolute",
              inset: 0,
              WebkitMaskImage: `url(${src})`,
              WebkitMaskSize: "100% 100%",
              maskImage: `url(${src})`,
              maskSize: "100% 100%",
              background: `linear-gradient(105deg, rgba(255,255,255,0) ${sweep * 140 - 30}%, rgba(255,210,210,0.95) ${sweep * 140 - 15}%, rgba(255,255,255,0) ${sweep * 140}%)`,
              mixBlendMode: "screen",
            }}
          />
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1035, textAlign: "center", fontFamily: FONT.sans, fontWeight: 500, fontSize: 44, letterSpacing: 2, color: "rgba(255,255,255,0.92)", opacity: tag, transform: `translateY(${(1 - tag) * 14}px)` }}>
        Curiosity starts here.
      </div>
    </AbsoluteFill>
  );
};


