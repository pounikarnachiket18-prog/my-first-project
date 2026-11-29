import React from "react";
import { AbsoluteFill, OffthreadVideo, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COL, Cat, DISPLAY, MONO, SANS, WORD } from "./theme";
import { ChapterTitle, LetterTile, SmsCard, Stamp, fade, suffixPos } from "./ui";

const Clip: React.FC<{ src: string; from?: number; dark?: number; filter?: string }> = ({ src, from = 0, dark = 0, filter }) => (
  <AbsoluteFill>
    <OffthreadVideo src={staticFile(`clips/${src}.mp4`)} startFrom={from} muted style={{ filter }} />
    <AbsoluteFill style={{ background: `rgba(0,0,0,${dark})` }} />
  </AbsoluteFill>
);

const TopShade: React.FC<{ h?: number; o?: number }> = ({ h = 1000, o = 0.75 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,${o}) 0%, rgba(0,0,0,0) ${h / 19.2}%)` }} />
);
const BottomShade: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,.85) 0%, rgba(0,0,0,0) 30%)" }} />
);

// Card that slides up into place.
const Arrive: React.FC<{ f: number; at: number; top: number; children: React.ReactNode; tilt?: number }> = ({ f, at, top, children, tilt = 0 }) => {
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - at, fps, config: { damping: 15, stiffness: 150 } });
  if (f < at) return null;
  return (
    <div style={{ position: "absolute", top, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: Math.min(1, s * 1.4), transform: `translateY(${(1 - s) * 120}px) rotate(${(1 - s) * tilt}deg) scale(${0.92 + 0.08 * s})` }}>
      {children}
    </div>
  );
};

const LightRays: React.FC<{ color: string; f: number }> = ({ color, f }) => (
  <AbsoluteFill style={{ overflow: "hidden" }}>
    <div style={{ position: "absolute", left: -540, top: -900, width: 2160, height: 2160, background: `conic-gradient(from ${f * 0.25}deg at 50% 50%, transparent 0deg, ${color}22 10deg, transparent 22deg, transparent 60deg, ${color}18 72deg, transparent 84deg, transparent 140deg, ${color}22 150deg, transparent 164deg, transparent 360deg)` }} />
  </AbsoluteFill>
);

const Particles: React.FC<{ color: string; f: number; n?: number }> = ({ color, f, n = 40 }) => (
  <AbsoluteFill>
    {new Array(n).fill(0).map((_, i) => {
      const x = random(`px${i}`) * 1080;
      const y = (random(`py${i}`) * 1920 - f * (0.5 + random(`pv${i}`) * 1.5) + 1920 * 2) % 1920;
      const r = 2 + random(`pr${i}`) * 4;
      return <div key={i} style={{ position: "absolute", left: x, top: y, width: r, height: r, borderRadius: r, background: color, opacity: 0.25 + 0.4 * random(`po${i}`), boxShadow: `0 0 8px ${color}` }} />;
    })}
  </AbsoluteFill>
);

/* ---------------- 6. G — stamp clip, then the government SMS ---------------- */
const GOV = "VK-MUNCPL-G";
export const GScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..270
  const impact = 46;
  const flash = f >= impact ? fade(f, impact, impact + 12, 0.55, 0) : 0;
  if (f < 120) {
    return (
      <AbsoluteFill>
        <Clip src="stamp" dark={0.1} />
        <TopShade h={1100} o={0.85} />
        <AbsoluteFill style={{ background: COL.G, opacity: flash, mixBlendMode: "screen" }} />
        {f >= impact && (
          <div style={{ position: "absolute", top: 250, width: "100%", display: "flex", justifyContent: "center" }}>
            <ChapterTitle f={f - impact} num="01" cat="G" word={WORD.G} />
          </div>
        )}
      </AbsoluteFill>
    );
  }
  const l = f - 120;
  const sp = suffixPos(GOV);
  const ring = fade(l, 40, 52);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 30%, #0E2550 0%, #050A18 60%, #02040A 100%)` }}>
      <LightRays color={COL.G} f={f} />
      <Particles color="#8FC2FF" f={f} n={30} />
      <div style={{ position: "absolute", top: 330, width: "100%", textAlign: "center", fontFamily: MONO, fontSize: 28, letterSpacing: "0.45em", color: COL.G, opacity: fade(l, 0, 12) }}>
        GOVERNMENT DEPARTMENT
      </div>
      <Arrive f={l} at={6} top={620}>
        <div style={{ position: "relative" }}>
          <SmsCard sender={GOV} glow={0.4 + 0.6 * ring} body="Property tax for 2026-27 is due on 31-Dec. Pay only via the official municipal portal. -Municipal Corp." />
          <div style={{ position: "absolute", left: sp.x - 32, top: sp.y - 32, width: 64, height: 64, borderRadius: 32, border: `4px solid ${COL.G}`, opacity: ring, transform: `scale(${1 + 0.06 * Math.sin(l / 4)})`, boxShadow: `0 0 30px ${COL.G}` }} />
          <div style={{ position: "absolute", left: sp.x - 150, top: -170, width: 300, display: "flex", flexDirection: "column", alignItems: "center", opacity: fade(l, 56, 68), transform: `translateY(${(1 - fade(l, 56, 68)) * 20}px)` }}>
            <div style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 60, color: "white", textShadow: `0 0 30px ${COL.G}` }}>
              <span style={{ color: COL.G }}>G</span> = Govt.
            </div>
            <div style={{ width: 4, height: 70, background: COL.G, marginTop: 6, boxShadow: `0 0 12px ${COL.G}` }} />
          </div>
        </div>
      </Arrive>
    </AbsoluteFill>
  );
};

/* ---------------- 7. P — sale burst + offer SMS ---------------- */
export const PScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..150
  return (
    <AbsoluteFill>
      <Clip src="sale" dark={fade(f, 30, 50, 0.1, 0.45)} />
      <TopShade h={900} o={0.7} />
      <BottomShade />
      <div style={{ position: "absolute", top: 200, width: "100%", display: "flex", justifyContent: "center", transform: `scale(${fade(f, 40, 60, 1, 0.78)})`, transformOrigin: "50% 0%" }}>
        <ChapterTitle f={f - 4} num="02" cat="P" word={WORD.P} />
      </div>
      <Arrive f={f} at={44} top={760} tilt={-4}>
        <SmsCard sender="VM-SHOPZY-P" body="FLAT 50% OFF on everything! Sale ends tonight. Shop now." />
      </Arrive>
      <Arrive f={f} at={62} top={960} tilt={4}>
        <SmsCard sender="AD-STYLKR-P" body="₹200 cashback on your next order. Use code SAVE200." />
      </Arrive>
      <Arrive f={f} at={80} top={1160} tilt={-3}>
        <SmsCard sender="BZ-FOODIE-P" body="Weekend offer: 2 pizzas @ ₹399 only!" />
      </Arrive>
    </AbsoluteFill>
  );
};

/* ---------------- 8. S — graphics only ---------------- */
export const SScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..180
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 25%, #2A1650 0%, #0D0820 55%, #04030A 100%)" }}>
      <LightRays color={COL.S} f={f} />
      <Particles color="#D2B6FF" f={f} n={36} />
      <div style={{ position: "absolute", top: 200, width: "100%", display: "flex", justifyContent: "center", transform: `scale(${fade(f, 40, 60, 1, 0.78)})`, transformOrigin: "50% 0%" }}>
        <ChapterTitle f={f - 4} num="03" cat="S" word={WORD.S} />
      </div>
      <Arrive f={f} at={52} top={760}>
        <SmsCard sender="JD-QUIKDL-S" body="📦 Your order #4521 is out for delivery. Arriving today by 7 PM." />
      </Arrive>
      <Arrive f={f} at={84} top={960}>
        <SmsCard sender="VM-CLINIC-S" body="📅 Reminder: your appointment is tomorrow at 10:30 AM." />
      </Arrive>
      <Arrive f={f} at={116} top={1160}>
        <SmsCard sender="AX-HELPDK-S" body="✅ Your complaint #88210 has been resolved. Thank you." />
      </Arrive>
    </AbsoluteFill>
  );
};

/* ---------------- 9. T — vault + bank SMS ---------------- */
export const TScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..150
  return (
    <AbsoluteFill>
      <Clip src="vault" from={15} dark={fade(f, 50, 70, 0, 0.4)} />
      <TopShade h={800} o={0.6} />
      <BottomShade />
      <div style={{ position: "absolute", top: 200, width: "100%", display: "flex", justifyContent: "center", transform: `scale(${fade(f, 60, 76, 1, 0.74)})`, transformOrigin: "50% 0%" }}>
        {f >= 18 && <ChapterTitle f={f - 18} num="04" cat="T" word={WORD.T} />}
      </div>
      <Arrive f={f} at={66} top={790}>
        <SmsCard sender="AX-ABCBNK-T" bodySize={29} body="Rs 2,500 debited from A/c XX4821 on 29-Nov. Not you? Call your bank." />
      </Arrive>
      <Arrive f={f} at={82} top={980}>
        <SmsCard sender="AX-ABCBNK-T" bodySize={29} body={<>482913 is your OTP for a txn of Rs 2,500. <b style={{ color: "white" }}>Do not share it with anyone.</b></>} />
      </Arrive>
      <Arrive f={f} at={98} top={1170}>
        <SmsCard sender="AX-ABCBNK-T" bodySize={29} body="Payment of Rs 499 to QuickMart was successful." />
      </Arrive>
    </AbsoluteFill>
  );
};

/* ---------------- 10. RECAP grid ---------------- */
const GRID: { c: Cat; x: number; y: number }[] = [
  { c: "G", x: 300, y: 560 },
  { c: "P", x: 780, y: 560 },
  { c: "S", x: 300, y: 1000 },
  { c: "T", x: 780, y: 1000 },
];
export const RecapScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..240
  const { fps } = useVideoConfig();
  const NEWID = "JD-QUIKDL-S";
  const cardS = spring({ frame: f - 100, fps, config: { damping: 15, stiffness: 140 } });
  const cardTop = 170;
  const sp = suffixPos(NEWID);
  const cardLeft = 80;
  const fly = fade(f, 128, 150);
  const sx = cardLeft + sp.x;
  const sy = cardTop + sp.y;
  const tx = 300;
  const ty = 1000;
  const fx = sx + (tx - sx) * fly;
  const fy = sy + (ty - sy) * fly - Math.sin(fly * Math.PI) * 180;
  const hit = f >= 150 ? fade(f, 150, 164, 1, 0) : 0;
  const allGlow = fade(f, 190, 205);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #101626 0%, #04060B 70%)" }}>
      {GRID.map(({ c, x, y }, i) => {
        const s = spring({ frame: f - i * 7, fps, config: { damping: 13, stiffness: 160 } });
        const isS = c === "S";
        const g = 0.35 + 0.55 * allGlow + (isS ? 0.6 * hit + (f > 150 ? 0.3 : 0) : 0);
        return (
          <div key={c} style={{ position: "absolute", left: x - 115, top: y - 115, opacity: s, transform: `scale(${(0.6 + 0.4 * s) * (1 + (isS ? 0.12 * hit : 0))})` }}>
            <LetterTile letter={c} color={COL[c]} size={230} glow={Math.min(1, g)} />
            <div style={{ position: "absolute", top: 250, left: -100, width: 430, textAlign: "center", fontFamily: DISPLAY, fontWeight: 800, fontSize: 40, letterSpacing: "0.06em", color: "white", textShadow: `0 0 20px ${COL[c]}` }}>
              {WORD[c]}
            </div>
            {isS && f >= 150 && (
              <div style={{ position: "absolute", right: -26, top: -26, width: 76, height: 76, borderRadius: 38, background: COL.T, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 46, color: "#04120A", fontWeight: 900, fontFamily: SANS, transform: `scale(${spring({ frame: f - 150, fps, config: { damping: 9, stiffness: 220 } })})` }}>
                ✓
              </div>
            )}
          </div>
        );
      })}
      {f >= 100 && (
        <div style={{ position: "absolute", top: cardTop, left: cardLeft, opacity: Math.min(1, cardS * 1.5) * fade(f, 175, 190, 1, 0), transform: `translateY(${(1 - cardS) * -120}px)` }}>
          <SmsCard sender={NEWID} glow={fly < 1 && f >= 128 ? 0 : 1} body="Your parcel is arriving today." />
        </div>
      )}
      {f >= 128 && f < 152 && (
        <div style={{ position: "absolute", left: fx - 30, top: fy - 34, fontFamily: MONO, fontWeight: 700, fontSize: 34 + 60 * fly, color: COL.S, textShadow: `0 0 30px ${COL.S}` }}>S</div>
      )}
    </AbsoluteFill>
  );
};

/* ---------------- 11. WARNING ---------------- */
export const WarningScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..210
  const blink = f % 20 < 12 ? 1 : 0.35;
  const pulse = 0.25 + 0.2 * Math.max(0, Math.sin(f / 5));
  return (
    <AbsoluteFill>
      <Clip src="hook" dark={0.35} filter="saturate(1.2) contrast(1.15)" />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 30%, rgba(120,0,0,${pulse}) 100%)` }} />
      <TopShade h={700} o={0.6} />
      <BottomShade />
      <div style={{ position: "absolute", top: 260, width: "100%", textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 40, letterSpacing: "0.45em", color: COL.red, opacity: fade(f, 4, 12) * blink, textShadow: `0 0 24px ${COL.red}` }}>
        ⚠ SAVDHAAN
      </div>
      <Arrive f={f} at={16} top={520}>
        <SmsCard
          sender="AD-KYCALR-S"
          border={`2px solid ${COL.red}88`}
          glow={0}
          body={
            <>
              Dear customer, your account will be <b style={{ color: "white" }}>BLOCKED</b> today. Update KYC now:{" "}
              <span style={{ color: "#7DB3FF", textDecoration: "underline" }}>kyc-updte.xyz</span>
            </>
          }
        />
      </Arrive>
      <Arrive f={f} at={56} top={900}>
        <SmsCard
          sender="+91 98XXX XX512"
          border={`2px solid ${COL.red}88`}
          glow={0}
          body={
            <>
              Share the <b style={{ color: COL.red }}>OTP</b> sent to your phone to verify your account.
            </>
          }
        />
      </Arrive>
      <div style={{ position: "absolute", top: 735, width: "100%", display: "flex", justifyContent: "center" }}>
        <Stamp f={f - 92} text="LINK PE CLICK MAT KARO" rot={-7} />
      </div>
      <div style={{ position: "absolute", top: 1080, width: "100%", display: "flex", justifyContent: "center" }}>
        <Stamp f={f - 136} text="OTP SHARE MAT KARO" rot={6} />
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- 12. SHARE / END ---------------- */
export const CtaScene: React.FC = () => {
  const f = useCurrentFrame(); // 0..240
  const { fps } = useVideoConfig();
  const merge = fade(f, 70, 100);
  const icon = spring({ frame: f - 96, fps, config: { damping: 11, stiffness: 170 } });
  const txt = fade(f, 104, 120);
  const end = fade(f, 196, 214);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #2A1E10 0%, #0B0A10 55%, #030305 100%)" }}>
      <Particles color="#FFD9A0" f={f} n={30} />
      {(["G", "P", "S", "T"] as const).map((c, i) => {
        const s = spring({ frame: f - i * 5, fps, config: { damping: 13, stiffness: 160 } });
        const x0 = 540 + (i - 1.5) * 238;
        const x = x0 + (540 - x0) * merge;
        return (
          <div key={c} style={{ position: "absolute", left: x - 95, top: 640, opacity: s * (1 - merge), transform: `scale(${(0.6 + 0.4 * s) * (1 - 0.6 * merge)})` }}>
            <LetterTile letter={c} color={COL[c]} size={190} glow={0.6} />
          </div>
        );
      })}
      {f >= 96 && (
        <div style={{ position: "absolute", left: 540 - 120, top: 615, width: 240, height: 240, borderRadius: 120, background: "linear-gradient(150deg,#FFFFFF22,#FFFFFF08)", border: "3px solid #FFFFFF66", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${icon})`, boxShadow: "0 0 80px rgba(255,200,120,.35)", opacity: 1 - end }}>
          <svg width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="18" cy="5" r="3" />
            <circle cx="6" cy="12" r="3" />
            <circle cx="18" cy="19" r="3" />
            <line x1="8.6" y1="13.5" x2="15.4" y2="17.5" />
            <line x1="15.4" y1="6.5" x2="8.6" y2="10.5" />
          </svg>
        </div>
      )}
      <div style={{ position: "absolute", top: 930, width: "100%", textAlign: "center", opacity: txt * (1 - end), transform: `translateY(${(1 - txt) * 20}px)` }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 84, color: "white", lineHeight: 1.1 }}>
          Family ke saath
          <br />
          <span style={{ color: "#FFC56B", textShadow: "0 0 30px rgba(255,180,80,.6)" }}>SHARE karo</span>
        </div>
      </div>
      {/* final card */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: end }}>
        <div style={{ display: "flex", gap: 22, marginBottom: 50 }}>
          {(["G", "P", "S", "T"] as const).map((c) => (
            <LetterTile key={c} letter={c} color={COL[c]} size={130} glow={0.7} />
          ))}
        </div>
        <div style={{ fontFamily: MONO, fontSize: 30, letterSpacing: "0.4em", color: "#C9CFDB" }}>SMS SUFFIX DECODED</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

