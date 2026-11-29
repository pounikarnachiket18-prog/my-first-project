/** 0:27–0:52 — the four category chapters, each with its own world. */
import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { COL, WORD } from "../sms/theme";
import { ChapterTitle2, Connector, Kinetic, Label, NotifCard, cardSuffix } from "./cards";
import C from "./cues.json";
import { GlossFloor } from "./letters";
import { Box3D, Cam, Dust, Floor, Letter3D, Obj, Shaft, Stage, clamp01, easeOut, kf, prog, project, shake } from "./three";

const Clip: React.FC<{ src: string; from?: number; style?: React.CSSProperties }> = ({ src, from = 0, style }) => (
  <OffthreadVideo src={staticFile(`clips/${src}.mp4`)} startFrom={from} muted style={{ width: "100%", height: "100%", objectFit: "cover", ...style }} />
);
const Shade: React.FC<{ top?: number; bottom?: number }> = ({ top = 0.75, bottom = 0.8 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,${top}) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 55%, rgba(0,0,0,${bottom}) 100%)` }} />
);

/* ================= G — marble government hall ================= */
const GOV = "VK-MUNCPL-G";
const GOV_BODY = "Property tax for 2026-27 is due on 31-Dec. Pay only via the official municipal portal. -Municipal Corp.";
const G_CARD = { left: 70, top: 1110 };

const Column: React.FC<{ h: number }> = ({ h }) => (
  <>
    <div style={{ position: "absolute", left: -65, top: -h, width: 130, height: h, background: "linear-gradient(90deg, #1A2131 0%, #5F6C86 22%, #C3CDE0 45%, #8C99B3 60%, #2A3346 85%, #141A27 100%)" }}>
      {new Array(5).fill(0).map((_, i) => (
        <div key={i} style={{ position: "absolute", top: 0, bottom: 0, left: 14 + i * 24, width: 3, background: "rgba(0,0,0,0.18)" }} />
      ))}
    </div>
    <div style={{ position: "absolute", left: -88, top: -h - 46, width: 176, height: 46, background: "linear-gradient(180deg,#D4DCEA,#7A869E)" }} />
    <div style={{ position: "absolute", left: -88, top: -40, width: 176, height: 40, background: "linear-gradient(180deg,#8E9AB2,#3B4459)" }} />
  </>
);

export const GScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 810;
  const impact = C.G.impact - 810;
  const hallAt = C.G.hall - 810;
  if (f < hallAt) {
    const sh = shake(f, impact, 16, 9);
    const flash = f >= impact ? 0.5 * (1 - prog(f, impact, impact + 12)) : 0;
    const out = prog(f, hallAt - 8, hallAt);
    return (
      <AbsoluteFill style={{ background: "black" }}>
        <AbsoluteFill style={{ transform: `translate(${sh.x}px, ${sh.y}px) rotate(${sh.r}deg) scale(${1.04 + 0.12 * out})` }}>
          <Clip src="stamp" />
        </AbsoluteFill>
        <Shade top={0.85} bottom={0.75} />
        <AbsoluteFill style={{ background: COL.G, opacity: flash, mixBlendMode: "screen" }} />
        <div style={{ position: "absolute", top: 230, width: "100%" }}>
          <ChapterTitle2 t={f - impact - 2} num="01" word={WORD.G} color={COL.G} />
        </div>
        <AbsoluteFill style={{ background: "white", opacity: out * 0.85 }} />
      </AbsoluteFill>
    );
  }
  const h = f - hallAt;
  const cam: Cam = {
    dolly: kf(h, [
      [0, -700],
      [70, -60],
      [161, 110],
      [175, 520],
    ]),
    ry: kf(h, [
      [0, -18],
      [161, 9],
    ]),
    rx: kf(h, [
      [0, 6],
      [70, -6],
    ]),
    y: kf(h, [
      [0, 120],
      [70, 300],
    ]),
  };
  const gGlow = 0.25 + 0.65 * prog(h, 6, 30);
  const cardT = g - C.G.card;
  const sfx = cardSuffix(GOV);
  const a = { x: G_CARD.left + sfx.x, y: G_CARD.top + sfx.y - 26 };
  const gp = project([150, 140, 60], cam);
  const conn = prog(g, C.G.connector, C.G.connector + 15);
  const lab = g - C.G.label;
  const whip = prog(g, C.G.exit, C.G.exit + 14);
  const intro = 1 - prog(h, 0, 10);
  return (
    <AbsoluteFill style={{ background: "#03060E" }}>
      <AbsoluteFill style={{ filter: whip > 0 ? `blur(${whip * 14}px)` : undefined }}>
        <Stage cam={cam}>
          {/* back wall with tall windows */}
          <Obj z={-2600} y={-300}>
            <div style={{ position: "absolute", left: -1800, top: -1400, width: 3600, height: 2400, background: "linear-gradient(180deg,#0B1428,#060A14)" }} />
            {[-760, 0, 760].map((x) => (
              <div key={x} style={{ position: "absolute", left: x - 170, top: -1100, width: 340, height: 1000, borderRadius: "170px 170px 0 0", background: "linear-gradient(180deg, #DDEBFF 0%, #7FA8E8 55%, #2B4B86 100%)", boxShadow: "0 0 160px 40px rgba(120,170,255,.35)" }} />
            ))}
          </Obj>
          {[-520, 0, 520].map((x, i) => (
            <Obj key={x} x={x * 0.8} y={-500} z={-1500}>
              <Shaft w={700} h={2600} color="#9CC3FF" angle={[-14, 0, 14][i]} opacity={0.3} />
            </Obj>
          ))}
          <Floor
            y={320}
            bg="radial-gradient(ellipse 35% 35% at 50% 52%, rgba(76,155,255,.25) 0%, rgba(9,15,30,.95) 60%), repeating-linear-gradient(90deg, rgba(200,220,255,.05) 0 3px, transparent 3px 320px), repeating-linear-gradient(0deg, rgba(200,220,255,.05) 0 3px, transparent 3px 320px), linear-gradient(#0C1426,#0C1426)"
          />
          {[-1, 1].map((side) =>
            [-250, -850, -1450, -2050].map((z) => (
              <Obj key={`${side}${z}`} x={side * 600} y={320} z={z}>
                <Column h={1500} />
              </Obj>
            )),
          )}
          {/* plinth + carved G */}
          <Obj y={265}>
            <Box3D w={600} h={110} d={340} faces={{ front: "linear-gradient(180deg,#9AA4B8,#4A5368)", side: "#3B4356", top: "linear-gradient(180deg,#C6CEDD,#8C96AB)" }} />
          </Obj>
          <Obj y={319} rx={90}>
            <div style={{ position: "absolute", left: -420, top: -260, width: 840, height: 520, borderRadius: "50%", background: `radial-gradient(ellipse, ${COL.G}55, transparent 70%)`, opacity: gGlow }} />
          </Obj>
          <Obj y={0} ry={kf(h, [[0, -25], [90, 0]])}>
            <Letter3D ch="G" size={420} color={COL.G} finish="stone" glow={gGlow} depth={90} layers={16} />
          </Obj>
          <Dust f={f} n={60} color="#CFE2FF" spread={[1800, 2200, 2400]} focusZ={0} seed="gh" size={4} />
        </Stage>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "white", opacity: intro * 0.85 }} />
      <div style={{ position: "absolute", top: 200, width: "100%", opacity: 1 - whip }}>
        <Label text="GOVERNMENT DEPARTMENT" t={h - 8} color="#A9CBFF" size={27} />
      </div>
      <Connector a={a} b={gp} p={conn} color={COL.G} bend={0.45} o={1 - whip} />
      {lab >= 0 && (
        <div style={{ position: "absolute", left: Math.min(gp.x + 24, 1080 - 330), top: gp.y - 92, opacity: 1 - whip }}>
          <Kinetic text="G = Govt." t={lab} size={56} glow={COL.G} stagger={1.2} />
        </div>
      )}
      <div style={{ position: "absolute", left: G_CARD.left, top: G_CARD.top, transform: `scale(${1 + whip * 1.6})`, transformOrigin: "50% 30%" }}>
        <NotifCard sender={GOV} body={GOV_BODY} t={cardT} exitT={C.G.exit - C.G.card} />
      </div>
    </AbsoluteFill>
  );
};

/* ================= P — neon bazaar ================= */
const P_CARDS = [
  { id: "VM-SHOPZY-P", body: "FLAT 50% OFF on everything! Sale ends tonight. Shop now.", rot: -3.2, top: 850, x: 56 },
  { id: "AD-STYLKR-P", body: "₹200 cashback on your next order. Use code SAVE200.", rot: 2.4, top: 1035, x: 84 },
  { id: "BZ-FOODIE-P", body: "Weekend offer: 2 pizzas @ ₹399 only!", rot: -1.6, top: 1220, x: 64 },
];
const neonOn = (g: number) => {
  const [a, b, c, d] = C.P.flicker;
  if (g >= d) return 1;
  if ((g >= a && g < a + 2) || (g >= b && g < b + 3) || g === c) return 1;
  return 0;
};

const Tag: React.FC<{ color: string; glyph: string; blur: number }> = ({ color, glyph, blur }) => (
  <>
    <div style={{ position: "absolute", left: -1, top: -900, width: 2, height: 900, background: "rgba(230,220,200,.35)" }} />
    <div
      style={{
        position: "absolute",
        left: -60,
        top: 0,
        width: 120,
        height: 170,
        borderRadius: "16px 16px 22px 22px",
        clipPath: "polygon(30% 0, 70% 0, 100% 18%, 100% 100%, 0 100%, 0 18%)",
        background: `linear-gradient(160deg, ${color}, ${color}BB)`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: "'Inter Display', sans-serif",
        fontWeight: 900,
        fontSize: 64,
        color: "white",
        filter: blur ? `blur(${blur}px)` : undefined,
        boxShadow: "inset 0 -8px 0 rgba(0,0,0,.15)",
      }}
    >
      <div style={{ position: "absolute", top: 14, width: 16, height: 16, borderRadius: 8, background: "#1A0F08" }} />
      <span style={{ marginTop: 20 }}>{glyph}</span>
    </div>
  </>
);

export const PScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 1080;
  const on = neonOn(g);
  const exit = prog(g, C.P.exit, 1230);
  const cam: Cam = {
    x: kf(f, [
      [0, -150],
      [132, 110],
    ]),
    ry: kf(f, [
      [0, 9],
      [132, -7],
    ]),
    y: kf(f, [
      [0, 0],
      [132, 0],
      [150, 1100],
    ]),
    dolly: kf(f, [
      [0, -40],
      [132, 60],
    ]),
  };
  const tags = [
    [-430, -560, -500, "#FF8C2B", "%"],
    [380, -640, -380, "#FF4D6D", "₹"],
    [-250, -760, -900, "#FFD23F", "%"],
    [470, -300, 260, "#FF8C2B", "₹"],
    [-480, -180, 320, "#FF4D6D", "%"],
    [140, -900, -1100, "#FF8C2B", "%"],
  ] as const;
  return (
    <AbsoluteFill style={{ background: "#0A0503" }}>
      <AbsoluteFill style={{ transform: `scale(${1.1 + 0.04 * (f / 150)}) translateY(${-exit * 700}px)` }}>
        <Clip src="sale" style={{ filter: "blur(5px) brightness(0.5) saturate(1.2)" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 33%, rgba(255,140,43,${0.25 * on}) 0%, transparent 45%)`, mixBlendMode: "screen" }} />
      <Stage cam={cam}>
        {/* neon sign on a backplate */}
        <Obj y={-330} z={-160}>
          <Box3D
            w={360}
            h={420}
            d={26}
            radius={20}
            faces={{ front: `radial-gradient(circle at 50% 50%, rgba(255,140,43,${0.35 * on}) 0%, #1B120D 70%)`, side: "#120B08", top: "#2A1C14" }}
          />
        </Obj>
        <Obj y={-330} z={-120}>
          <Letter3D ch="P" size={320} color={COL.P} finish="neon" on={on} />
        </Obj>
        {tags.map(([x, y, z, col, gl], i) => (
          <Obj key={i} x={x} y={y} z={z} ry={26 * Math.sin(f / 14 + i * 1.7)} rz={5 * Math.sin(f / 17 + i)}>
            <Tag color={col} glyph={gl} blur={z > 200 ? 5 : z < -800 ? 3 : 0} />
          </Obj>
        ))}
        <Dust f={f} n={34} color="#FFC861" spread={[1600, 2400, 1400]} seed="pc" speed={-5} size={7} focusZ={0} />
      </Stage>
      <Shade top={0.7} bottom={0.65} />
      <div style={{ position: "absolute", top: 160, width: "100%", opacity: 1 - exit }}>
        <ChapterTitle2 t={g - C.P.flicker[3]} num="02" word={WORD.P} color={COL.P} />
      </div>
      {P_CARDS.map((c, i) => (
        <div key={c.id} style={{ position: "absolute", left: c.x, top: c.top - exit * 900, transform: `rotate(${c.rot * (1 - 0.5 * prog(g - C.P.cards[i], 0, 20, easeOut))}deg)` }}>
          <NotifCard sender={c.id} body={c.body} t={g - C.P.cards[i]} width={930} tilt={36} iconBg="linear-gradient(160deg,#FFB067,#FF7A1A)" icon="tag" />
        </div>
      ))}
    </AbsoluteFill>
  );
};

/* ================= S — logistics conveyor ================= */
const S_CARDS = [
  { id: "JD-QUIKDL-S", body: "Your order #4521 is out for delivery. Arriving today by 7 PM.", icon: "parcel" as const, top: 830 },
  { id: "VM-CLINIC-S", body: "Reminder: your appointment is tomorrow at 10:30 AM.", icon: "calendar" as const, top: 1020 },
  { id: "AX-HELPDK-S", body: "Your complaint #88210 has been resolved. Thank you.", icon: "check" as const, top: 1210 },
];
const V0 = 30;
const belt = (f: number) => {
  const stop = C.S.stop - 1230;
  if (f < stop) return V0 * f;
  const t = Math.min(f - stop, 12);
  return V0 * stop + V0 * t - (V0 / 24) * t * t;
};
const BELT_END = V0 * (C.S.stop - 1230) + V0 * 12 - (V0 / 24) * 144;

const Cardboard: React.FC = () => (
  <Box3D
    w={190}
    h={150}
    d={190}
    faces={{
      front: "linear-gradient(170deg,#C7966A,#9C6C44)",
      side: "linear-gradient(170deg,#A97B52,#7E5534)",
      top: "linear-gradient(90deg, #D2A577 42%, #E3C49C 42% 58%, #D2A577 58%)",
    }}
    frontStyle={{ boxShadow: "inset 0 0 30px rgba(0,0,0,.25)" }}
  />
);

export const SScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 1230;
  const D = belt(f);
  const whip = prog(g, C.S.exit, 1410);
  const cam: Cam = {
    y: kf(f, [
      [0, -800],
      [32, 420],
    ]),
    rx: kf(f, [
      [0, -34],
      [32, -17],
    ]),
    ry: kf(f, [
      [0, -34],
      [166, -20],
      [180, 30],
    ]),
    dolly: kf(f, [
      [0, -260],
      [166, 40],
    ]),
  };
  const stopT = C.S.stop - 1230;
  const sx = D - BELT_END;
  const clunk = f >= stopT ? 7 * Math.sin(prog(f, stopT, stopT + 10) * Math.PI) * (1 - prog(f, stopT, stopT + 10)) : 0;
  const scan = prog(g, C.S.scan, C.S.scan + 18);
  const scanOn = g >= C.S.scan && g < C.S.scan + 22;
  const line = prog(g, C.S.line, C.S.line + 82);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 60% at 50% 30%, #2A1652 0%, #0C0720 55%, #040309 100%)" }}>
      <AbsoluteFill style={{ filter: whip > 0 ? `blur(${whip * 16}px)` : undefined }}>
        <Stage cam={cam}>
          <GlossFloor y={520} tint="#B07CFF" />
          {/* belt surface (moving rubber) */}
          <Obj y={240} rx={90}>
            <div style={{ position: "absolute", left: -1800, top: -150, width: 3600, height: 300, background: "repeating-linear-gradient(90deg, #1E1A2A 0 44px, #2C2640 44px 50px)", backgroundPositionX: D, boxShadow: "0 0 0 2px #3A3350" }} />
          </Obj>
          {[-162, 162].map((z) => (
            <Obj key={z} y={252} z={z}>
              <Box3D w={3600} h={34} d={20} faces={{ front: "linear-gradient(180deg,#8A86A0,#3E3A52)", side: "#2A2738", top: "#B8B4CC" }} />
            </Obj>
          ))}
          {[2960, 1560, 860].map((o, i) => (
            <Obj key={i} x={(((D + o + 1800) % 3600) + 3600) % 3600 - 1800} y={165} ry={i * 8}>
              <Cardboard />
            </Obj>
          ))}
          {/* scanner arch */}
          {[-215, 215].map((z) => (
            <Obj key={z} y={-20} z={z}>
              <Box3D w={34} h={520} d={34} faces={{ front: "linear-gradient(90deg,#4B4561,#9D97B8,#4B4561)", side: "#3A354D", top: "#C9C3E0" }} />
            </Obj>
          ))}
          <Obj y={-280}>
            <Box3D w={40} h={40} d={470} faces={{ front: "#3A354D", side: `linear-gradient(90deg, ${COL.S}, #E6D6FF, ${COL.S})`, top: "#C9C3E0", bottom: COL.S }} />
          </Obj>
          {scanOn && (
            <Obj y={-260 + 500 * scan} rx={90}>
              <div style={{ position: "absolute", left: -200, top: -215, width: 400, height: 430, background: `linear-gradient(90deg, transparent, ${COL.S}88, transparent)`, boxShadow: `0 0 60px ${COL.S}` }} />
            </Obj>
          )}
          <Obj x={sx} y={90 + clunk} rx={-clunk * 1.2}>
            <Letter3D ch="S" size={250} color={COL.S} finish="acrylic" glow={0.5 + 0.4 * scan} depth={60} />
          </Obj>
          <Obj x={sx} y={239} rx={90}>
            <div style={{ position: "absolute", left: -110, top: -60, width: 220, height: 120, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(176,124,255,.55), transparent 70%)" }} />
          </Obj>
          <Dust f={f} n={30} color="#D9C2FF" spread={[1800, 1600, 1600]} seed="sd" size={4} />
        </Stage>
      </AbsoluteFill>
      <Shade top={0.6} bottom={0.5} />
      <div style={{ position: "absolute", top: 160, width: "100%", opacity: 1 - whip }}>
        <ChapterTitle2 t={g - C.S.stop - 4} num="03" word={WORD.S} color={COL.S} />
      </div>
      {/* service timeline */}
      <div style={{ position: "absolute", left: 92, top: 880, width: 4, height: 470 * line, background: `linear-gradient(180deg, ${COL.S}, ${COL.S}55)`, boxShadow: `0 0 12px ${COL.S}`, opacity: 1 - whip }} />
      {S_CARDS.map((c, i) => {
        const t = g - C.S.cards[i];
        const node = clamp01(t / 6);
        return (
          <React.Fragment key={c.id}>
            <div style={{ position: "absolute", left: 94 - 13, top: c.top + 84, width: 26, height: 26, borderRadius: 13, background: COL.S, boxShadow: `0 0 18px ${COL.S}`, transform: `scale(${node})`, opacity: 1 - whip }} />
            <div style={{ position: "absolute", left: 132, top: c.top, opacity: 1 - whip, transform: `translateX(${whip * 300}px)` }}>
              <NotifCard sender={c.id} body={c.body} t={t} width={910} icon={c.icon} iconBg="linear-gradient(160deg,#C9A2FF,#7B3FE4)" tilt={0} from="front" />
            </div>
          </React.Fragment>
        );
      })}
      <AbsoluteFill style={{ background: `linear-gradient(90deg, transparent, ${COL.T}55)`, opacity: whip, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

/* ================= T — vault ================= */
const T_CARDS = [
  { body: "Rs 2,500 debited from A/c XX4821 on 29-Nov. Not you? Call your bank.", icon: "lock" as const, marks: [], top: 860 },
  {
    body: "482913 is your OTP for a txn of Rs 2,500. Do not share it with anyone.",
    icon: "lock" as const,
    marks: [{ word: "482913", roll: true, bold: true, color: "#FFFFFF" }, ...["Do", "not", "share", "it", "with", "anyone"].map((w) => ({ word: w, bold: true, color: "#FFFFFF" }))],
    top: 1045,
  },
  { body: "Payment of Rs 499 to QuickMart was successful.", icon: "check" as const, marks: [], top: 1230 },
];

const Dial: React.FC<{ r: number; ticks: number; rot: number; w?: number; long?: number }> = ({ r, ticks, rot, w = 3, long = 5 }) => (
  <g transform={`rotate(${rot} 0 0)`}>
    <circle r={r} fill="none" stroke={COL.T} strokeOpacity={0.35} strokeWidth={2} />
    {new Array(ticks).fill(0).map((_, i) => {
      const a = (i / ticks) * Math.PI * 2;
      const L = i % long === 0 ? 26 : 12;
      return <line key={i} x1={Math.cos(a) * r} y1={Math.sin(a) * r} x2={Math.cos(a) * (r - L)} y2={Math.sin(a) * (r - L)} stroke={COL.T} strokeWidth={i % long === 0 ? w + 1 : w - 1} strokeOpacity={i % long === 0 ? 0.9 : 0.5} />;
    })}
  </g>
);

export const TScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 1410;
  const rise = prog(g, C.T.rise, C.T.lock, easeOut);
  const locked = g >= C.T.lock;
  const lockBounce = locked ? -14 * Math.sin(prog(g, C.T.lock, C.T.lock + 8) * Math.PI) : 0;
  const rings = prog(g, C.T.lock, C.T.lock + 14, easeOut);
  const stepRot = Math.floor(Math.max(0, g - C.T.lock) / 8) * 12 + 12 * prog((g - C.T.lock) % 8, 0, 3);
  const cam: Cam = {
    dolly: kf(f, [
      [0, -120],
      [150, 70],
    ]),
    ry: kf(f, [
      [0, -22],
      [52, 0],
      [150, 9],
    ]),
    y: 330,
  };
  const halo = 0.4 + 0.6 * rise;
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <AbsoluteFill style={{ transform: `scale(${1 + 0.06 * (f / 150)})` }}>
        <Clip src="vault" from={15} style={{ filter: `brightness(${1 - 0.5 * prog(f, 40, 70)})` }} />
      </AbsoluteFill>
      <Shade top={0.6} bottom={0.7} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 33%, rgba(47,224,138,${0.35 * halo}) 0%, transparent 40%)`, mixBlendMode: "screen" }} />
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: rings }}>
        <g transform={`translate(540 640) scale(${0.85 + 0.15 * rings})`} style={{ filter: `drop-shadow(0 0 8px ${COL.T})` }}>
          <Dial r={330} ticks={72} rot={f * 0.35} />
          <Dial r={272} ticks={36} rot={-stepRot} w={4} long={3} />
          <Dial r={220} ticks={24} rot={stepRot * 0.5} w={3} long={6} />
        </g>
      </svg>
      <Stage cam={cam}>
        <Obj y={700 * (1 - rise) + lockBounce} ry={(1 - rise) * 160}>
          <Letter3D ch="T" size={330} color={COL.T} finish="metal" glow={0.9} depth={70} />
        </Obj>
        <Dust f={f} n={30} color="#A8FFD2" spread={[1600, 1800, 1400]} seed="td" size={4} />
      </Stage>
      <div style={{ position: "absolute", top: 160, width: "100%" }}>
        <ChapterTitle2 t={g - C.T.title} num="04" word={WORD.T} color={COL.T} />
      </div>
      {T_CARDS.map((c, i) => (
        <div key={i} style={{ position: "absolute", left: 70, top: c.top }}>
          <NotifCard sender="AX-ABCBNK-T" body={c.body} t={g - C.T.cards[i]} icon={c.icon} iconBg="linear-gradient(160deg,#5BF2A8,#119C5A)" marks={c.marks} tilt={30} />
        </div>
      ))}
    </AbsoluteFill>
  );
};

