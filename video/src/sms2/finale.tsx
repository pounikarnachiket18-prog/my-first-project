/** 0:52–1:15 — recap, warning, share. */
import React from "react";
import { AbsoluteFill, OffthreadVideo, spring, staticFile, useCurrentFrame } from "remotion";
import { COL, Cat, DISPLAY, MONO, WORD } from "../sms/theme";
import { Icon, Kinetic, Label, NotifCard, Stamp2, cardSuffix } from "./cards";
import C from "./cues.json";
import { GlossFloor } from "./letters";
import { Box3D, Cam, Dust, Letter3D, Obj, Stage, easeOut, kf, prog, project, shake } from "./three";

/* ================= RECAP ================= */
const SLOTS: { c: Cat; x: number; y: number }[] = [
  { c: "G", x: -190, y: -190 },
  { c: "P", x: 190, y: -190 },
  { c: "S", x: -190, y: 190 },
  { c: "T", x: 190, y: 190 },
];
const FROM: Record<Cat, [number, number, number]> = { G: [-1500, -1100, -700], P: [1500, -1100, -700], S: [-1500, 900, -400], T: [0, 0, 500] };
const NEWID = "JD-QUIKDL-S";
const RC = { left: 70, top: 150 };

const Slab: React.FC<{ c: Cat; glow: number; power: number }> = ({ c, glow, power }) => {
  const col = COL[c];
  const live = power;
  return (
    <Box3D
      w={330}
      h={330}
      d={64}
      radius={34}
      faces={{
        front: live > 0 ? `linear-gradient(150deg, ${col}${Math.round(40 + 70 * live).toString(16)}, #0E1220 72%)` : "#0B0D14",
        side: live > 0 ? `${col}55` : "#0A0C12",
        top: live > 0 ? `${col}88` : "#10131B",
      }}
      frontStyle={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 6,
        boxShadow: `inset 0 2px 0 rgba(255,255,255,${0.25 * live}), inset 0 0 0 2px ${col}${live > 0 ? "99" : "22"}, 0 0 ${(30 + 80 * glow) * live}px ${col}`,
      }}
      front={
        <>
          <span style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 176, lineHeight: 1, color: live > 0 ? "white" : "#2A2E38", textShadow: live > 0 ? `0 0 ${20 + 30 * glow}px ${col}` : undefined }}>{c}</span>
          <span style={{ fontFamily: DISPLAY, fontWeight: 800, fontSize: 32, letterSpacing: "0.04em", color: live > 0 ? "white" : "#2A2E38" }}>{WORD[c]}</span>
        </>
      }
    />
  );
};

export const RecapScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + C.recap.start;
  const cam: Cam = {
    ry: kf(f, [
      [0, -12],
      [240, 10],
    ]),
    rx: kf(f, [
      [0, -4],
      [60, -10],
    ]),
    dolly: kf(f, [
      [0, -40],
      [200, 50],
    ]),
    y: 80,
  };
  const land: Record<Cat, number> = { T: 24, G: C.recap.fly[0] - C.recap.start + 16, P: C.recap.fly[1] - C.recap.start + 16, S: C.recap.fly[2] - C.recap.start + 16 };
  const startAt: Record<Cat, number> = { T: 0, G: C.recap.fly[0] - C.recap.start, P: C.recap.fly[1] - C.recap.start, S: C.recap.fly[2] - C.recap.start };
  const glowAll = prog(g, C.recap.glow, C.recap.glow + 14);
  const sSlot = SLOTS[2];
  const sp = project([sSlot.x, sSlot.y, 40], cam);
  const sCorner = project([sSlot.x + 150, sSlot.y - 150, 40], cam);
  const sfx = cardSuffix(NEWID);
  const from = { x: RC.left + sfx.x, y: RC.top + sfx.y };
  const fly = prog(g, C.recap.sFly, C.recap.sFly + 20);
  const fx = from.x + (sp.x - from.x) * fly;
  const fy = from.y + (sp.y - from.y) * fly - Math.sin(fly * Math.PI) * 200;
  const hit = g >= C.recap.check ? 1 - prog(g, C.recap.check, C.recap.check + 16) : 0;
  const env = 1 - prog(g, C.recap.off[3], C.recap.off[3] + 6);
  return (
    <AbsoluteFill style={{ background: "#04060B" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 45% at 50% 55%, #131A2C 0%, transparent 70%)", opacity: env }} />
      <Stage cam={cam}>
        <GlossFloor y={420} tint="#6D7BFF" />
        {SLOTS.map(({ c, x, y }, i) => {
          const p = prog(f, startAt[c], land[c]);
          const [ax, ay, az] = c === "T" ? [0, 0, 420] : FROM[c];
          const s = c === "T" ? 1.7 - 0.7 * p : 1;
          const power = g >= C.recap.off[i] ? 0 : 1;
          const bump = c === "S" ? 1 + 0.1 * hit : 1;
          if (f < startAt[c]) return null;
          return (
            <Obj key={c} x={ax + (x - ax) * p} y={ay + (y - ay) * p} z={az + (0 - az) * p} s={s * bump} ry={(1 - p) * (c === "T" ? 0 : 120)} rx={(1 - p) * -30}>
              <Slab c={c} glow={glowAll + (c === "S" ? hit : 0)} power={power} />
            </Obj>
          );
        })}
        <Dust f={f} n={22} color="#C4D2FF" spread={[1600, 1600, 1400]} seed="rc" size={4} />
      </Stage>
      <div style={{ position: "absolute", left: RC.left, top: RC.top }}>
        <NotifCard sender={NEWID} body="Your parcel is arriving today." t={g - C.recap.sms} exitT={C.recap.sms + 66 - C.recap.sms} from="above" tilt={0} icon="parcel" iconBg="linear-gradient(160deg,#C9A2FF,#7B3FE4)" />
      </div>
      {g >= C.recap.sFly && g < C.recap.sFly + 21 && (
        <div style={{ position: "absolute", left: fx - 40, top: fy - 50, fontFamily: MONO, fontWeight: 800, fontSize: 38 + 100 * fly, lineHeight: 1, color: COL.S, textShadow: `0 0 30px ${COL.S}` }}>S</div>
      )}
      {g >= C.recap.check && g < C.recap.off[2] && (
        <div style={{ position: "absolute", left: sCorner.x - 40, top: sCorner.y - 40, width: 80, height: 80, borderRadius: 40, background: COL.T, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${spring({ frame: g - C.recap.check, fps: 30, config: { damping: 9, stiffness: 220 } })})`, boxShadow: `0 0 24px ${COL.T}` }}>
          <Icon kind="check" size={58} color="#03140B" draw={prog(g, C.recap.check + 2, C.recap.check + 12)} />
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ================= WARNING ================= */
const SCAM1 = "AD-KYCALR-S";
const SCAM2 = "+91 98XXX XX512";

export const WarningScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + C.warning.start;
  const reveal = C.warning.reveal - C.warning.start;
  const s2 = C.warning.stamp2 - C.warning.start;
  const sh1 = shake(f, reveal, 20, 12);
  const sh2 = shake(f, s2, 12, 9);
  const sh = { x: sh1.x + sh2.x, y: sh1.y + sh2.y, r: sh1.r + sh2.r };
  const fadeUp = prog(f, 4, 50);
  const after = prog(f, reveal, reveal + 6);
  const pulse = after * (0.3 + 0.25 * Math.max(0, Math.sin((f - reveal) / 5)));
  const sway = (ph: number) => 1.4 * Math.sin(f / 17 + ph);
  const c1 = g - C.warning.card1;
  const c2 = g - C.warning.card2;
  const drop1 = prog(c1, 0, 16, easeOut);
  const drop2 = prog(c2, 0, 16, easeOut);
  const hl1 = prog(g, C.warning.box[0], C.warning.box[0] + 10);
  const hl2 = prog(g, C.warning.box[1], C.warning.box[1] + 10);
  const flash = f >= reveal ? 0.45 * (1 - prog(f, reveal, reveal + 12)) : 0;
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <AbsoluteFill style={{ transform: `translate(${sh.x}px, ${sh.y}px) rotate(${sh.r}deg)` }}>
        <AbsoluteFill style={{ opacity: fadeUp }}>
          <OffthreadVideo src={staticFile("clips/hook.mp4")} muted style={{ filter: `brightness(${0.45 + 0.25 * after}) saturate(${0.7 + 0.5 * after}) contrast(1.1)` }} />
        </AbsoluteFill>
        <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 30%, rgba(130,0,0,${0.15 + pulse}) 100%)` }} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.65) 0%, rgba(0,0,0,0) 25%, rgba(0,0,0,0) 60%, rgba(0,0,0,.7) 100%)" }} />
        {/* fishing line + hanging cards */}
        {c1 >= 0 && (
          <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "540px 0px", transform: `rotate(${sway(0)}deg)` }}>
            <div style={{ position: "absolute", left: 539, top: 0, width: 2, height: 470 * drop1, background: "linear-gradient(180deg, rgba(220,220,230,.2), rgba(230,230,240,.75))" }} />
            <div style={{ position: "absolute", left: 70, top: 470 - (1 - drop1) * 500 }}>
              <NotifCard
                sender={SCAM1}
                body="Dear customer, your account will be BLOCKED today. Update KYC now: kyc-updte.xyz"
                t={c1 + 6}
                tilt={0}
                icon="warn"
                iconBg="linear-gradient(160deg,#FF7A7A,#B31212)"
                suffixColor="#E9EDF5"
                border={`2px solid ${COL.red}88`}
                marks={[
                  { word: "BLOCKED", bold: true, color: "#FFFFFF" },
                  { word: "kyc-updte.xyz", color: "#8DBBFF", underline: true, hl: hl1 },
                ]}
              />
            </div>
            {c2 >= 0 && (
              <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "540px 690px", transform: `rotate(${sway(1.3) - sway(0)}deg)` }}>
                <div style={{ position: "absolute", left: 539, top: 690, width: 2, height: 130 * drop2, background: "rgba(230,230,240,.7)" }} />
                <div style={{ position: "absolute", left: 70, top: 820 - (1 - drop2) * 300 }}>
                  <NotifCard
                    sender={SCAM2}
                    body="Share the OTP sent to your phone to verify your account."
                    t={c2 + 6}
                    tilt={0}
                    icon="warn"
                    iconBg="linear-gradient(160deg,#FF7A7A,#B31212)"
                    border={`2px solid ${COL.red}88`}
                    marks={[{ word: "OTP", bold: true, color: COL.red, hl: hl2 }]}
                  />
                </div>
              </div>
            )}
          </div>
        )}
        <div style={{ position: "absolute", top: 700, width: "100%", display: "flex", justifyContent: "center" }}>
          <Stamp2 t={f - reveal} text="LINK PE CLICK MAT KARO" rot={-6} />
        </div>
        <div style={{ position: "absolute", top: 1045, width: "100%", display: "flex", justifyContent: "center" }}>
          <Stamp2 t={f - s2} text="OTP SHARE MAT KARO" rot={5} />
        </div>
        <div style={{ position: "absolute", top: 250, width: "100%", display: "flex", justifyContent: "center", alignItems: "center", gap: 18, opacity: f >= reveal + 2 ? (f % 24 < 16 ? 1 : 0.45) : 0 }}>
          <Icon kind="warn" size={52} color={COL.red} draw={prog(f, reveal + 2, reveal + 12)} />
          <Label text="SAVDHAAN" t={f - reveal - 2} color={COL.red} size={42} line={false} />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: COL.red, opacity: flash, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

/* ================= SHARE + END ================= */
const AVATARS = [
  { x: 200, y: 470 },
  { x: 540, y: 330 },
  { x: 880, y: 470 },
];
const Person: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 24 24">
    <circle cx="12" cy="8.5" r="4" fill="white" />
    <path d="M4 21c0-4.4 3.6-7.5 8-7.5s8 3.1 8 7.5" fill="white" />
  </svg>
);

export const CtaScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + C.cta.start;
  const conv = prog(g, C.cta.converge, C.cta.icon);
  const endT = g - C.cta.end;
  const end = prog(endT, 0, 16);
  const cam: Cam = {
    dolly: kf(f, [
      [0, -160],
      [96, 60],
    ]),
    ry: kf(f, [
      [0, -12],
      [96, 6],
    ]),
    rx: -8,
    y: 140,
  };
  const center = project([0, 0, 0], cam);
  const iconS = spring({ frame: g - C.cta.icon, fps: 30, config: { damping: 11, stiffness: 170 } });
  const endCam: Cam = { ry: 14 * Math.sin(endT / 30), rx: -10, dolly: kf(endT, [[0, -120], [54, 0]]), y: 60 };
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 55% at 50% 45%, #2C1F10 0%, #0B0A10 55%, #030305 100%)" }}>
      <AbsoluteFill style={{ opacity: 1 - end }}>
        <Stage cam={cam}>
          <GlossFloor y={150} tint="#FFB24D" />
          {(["G", "P", "S", "T"] as const).map((c, i) => {
            const up = spring({ frame: f - 4 - i * 4, fps: 30, config: { damping: 13, stiffness: 140 } });
            const x0 = (i - 1.5) * 230;
            if (conv >= 1) return null;
            return (
              <Obj key={c} x={x0 * (1 - conv)} y={300 * (1 - up) - 30 * Math.sin(conv * Math.PI)} s={1 - 0.85 * conv} ry={conv * 300}>
                <Letter3D ch={c} size={190} color={COL[c]} finish="metal" glow={0.6} depth={44} />
              </Obj>
            );
          })}
          <Dust f={f} n={40} color="#FFD9A0" spread={[1800, 2000, 1600]} seed="ct" size={6} />
        </Stage>
        {/* share hub with lines out to family */}
        {g >= C.cta.icon && (
          <>
            <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
              {AVATARS.map((a, i) => {
                const p = prog(g, C.cta.avatars[i] - 8, C.cta.avatars[i]);
                return <line key={i} x1={center.x} y1={center.y} x2={center.x + (a.x - center.x) * p} y2={center.y + (a.y - center.y) * p} stroke="#FFC56B" strokeWidth={4} strokeDasharray="2 14" strokeLinecap="round" />;
              })}
            </svg>
            {AVATARS.map((a, i) => {
              const s = spring({ frame: g - C.cta.avatars[i], fps: 30, config: { damping: 10, stiffness: 200 } });
              return (
                <div key={i} style={{ position: "absolute", left: a.x - 70, top: a.y - 70, width: 140, height: 140, borderRadius: 70, background: "linear-gradient(160deg,#FFCF85,#E08A2E)", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${s})`, boxShadow: "0 0 0 6px rgba(255,197,107,.25), 0 20px 40px rgba(0,0,0,.5)" }}>
                  <Person size={86} />
                </div>
              );
            })}
            <div style={{ position: "absolute", left: center.x - 120, top: center.y - 120, width: 240, height: 240, borderRadius: 120, background: "linear-gradient(150deg,#FFFFFF2A,#FFFFFF08)", border: "3px solid #FFFFFF77", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${iconS})`, boxShadow: "0 0 90px rgba(255,200,120,.45)" }}>
              <svg width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="18" cy="5" r="3" />
                <circle cx="6" cy="12" r="3" />
                <circle cx="18" cy="19" r="3" />
                <line x1="8.6" y1="13.5" x2="15.4" y2="17.5" />
                <line x1="15.4" y1="6.5" x2="8.6" y2="10.5" />
              </svg>
            </div>
          </>
        )}
        <div style={{ position: "absolute", top: 1100, width: "100%" }}>
          <Kinetic text="Family ke saath" t={g - C.cta.text} size={86} />
          <Kinetic text="SHARE karo" t={g - C.cta.text - 8} size={96} color="#FFC56B" glow="rgba(255,180,80,.7)" />
        </div>
      </AbsoluteFill>
      {endT >= 0 && (
        <AbsoluteFill style={{ opacity: end }}>
          <Stage cam={endCam}>
            <GlossFloor y={110} tint="#8090FF" />
            {(["G", "P", "S", "T"] as const).map((c, i) => (
              <Obj key={c} x={(i - 1.5) * 190} y={0} ry={8 * Math.sin(endT / 12 + i)}>
                <Letter3D ch={c} size={160} color={COL[c]} finish="metal" glow={0.7} depth={40} />
              </Obj>
            ))}
          </Stage>
          <div style={{ position: "absolute", top: 1180, width: "100%" }}>
            <Label text="SMS SUFFIX DECODED" t={endT - 6} color="#D5DBEA" size={32} />
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

