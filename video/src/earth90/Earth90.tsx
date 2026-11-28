import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BEATS, SHOTS, TOTAL } from "./timeline";
import { Plate } from "./components/Plate";
import { Captions } from "./components/Captions";
import { Place, SpeedCounter90 } from "./components/Speed";
import { Fade, Flash, Shake, impulse } from "../earth/components/Look";
import { Particles } from "../earth/components/Particles";
import { Headline, OrbitLabels, SideLabels, StrikeLine } from "../earth/components/Overlays";
import { Cut, CutLayer, CutLight, overlap } from "../lastflight/components/Cuts";
import { FONT } from "../earth/fonts";

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** A designed transition on every cut (whip pans join both shots into one continuous move; no black gaps). */
const CUTS: Cut[] = [
  { at: 150, kind: "zoom", h: 6 },       // from orbit straight down into New Delhi
  { at: 282, kind: "whip", h: 5 },       // Kartavya Path -> Sansad Bhavan
  { at: 360, kind: "whipVD", h: 5 },     // aerial tilts down to the walkway
  { at: 504, kind: "zoom", h: 5 },       // Delhi -> the equator from space
  { at: 594, kind: "whip", h: 5 },       // -> Mumbai street
  { at: 627, kind: "cut", h: 1 },        // the stop (impact)
  { at: 739, kind: "whip", h: 4 },
  { at: 832, kind: "whip", h: 5 },       // -> Delhi in the gale
  { at: 927, kind: "whipL", h: 5 },      // -> the dust wall
  { at: 1065, kind: "dissolve", h: 6 },
  { at: 1131, kind: "whip", h: 4 },      // -> Marine Drive
  { at: 1187, kind: "cut", h: 1 },
  { at: 1229, kind: "cut", h: 1 },       // wave hit
  { at: 1305, kind: "dissolve", h: 8 },  // aftermath
  { at: 1398, kind: "zoom", h: 6 },      // -> orbit diagram
  { at: 1578, kind: "dissolve", h: 8 },
  { at: 1683, kind: "whip", h: 4 },      // -> Thar
  { at: 1743, kind: "whipL", h: 4 },     // -> Ladakh
  { at: 1791, kind: "leak", h: 8 },      // -> Delhi, endless day
  { at: 1887, kind: "dissolve", h: 12 }, // day fades into the long night
  { at: 2058, kind: "leak", h: 10 },     // -> sunrise
  { at: 2135, kind: "zoom", h: 6 },      // pull out: Earth turning again
  { at: 2238, kind: "zoom", h: 6 },      // back down to India Gate at sunrise
  { at: 2520, kind: "dissolve", h: 12 }, // -> end card
];

const shakeAt = (f: number) =>
  impulse(f, BEATS.freeze, 8) * 22 +
  impulse(f, BEATS.groundStop, 8) * 40 + (f >= 627 && f < 832 ? 3 : 0) +
  (f >= 832 && f < 1065 ? 4.5 : 0) + impulse(f, BEATS.wall, 10) * 18 +
  (f >= 1065 && f < 1229 ? 5 + (f >= 1187 ? (f - 1187) * 0.45 : 0) : 0) +
  impulse(f, BEATS.waveHit, 10) * 36 +
  impulse(f, BEATS.finalHit, 6) * 12;

const Shots: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <Shake amp={shakeAt(f)} rot={shakeAt(f) * 0.04} speed={0.5} seed="e90" zoom={1.02}>
      {SHOTS.map((sh) => {
        const cin = CUTS.find((c) => c.at === sh.from);
        const cout = CUTS.find((c) => c.at === sh.to);
        const pre = overlap(cin), post = overlap(cout);
        return (
          <Sequence key={sh.id} from={sh.from - pre} durationInFrames={sh.to - sh.from + pre + post} name={sh.id}>
            <CutLayer f={f} cin={cin} cout={cout} width={width} height={height}>
              <Plate shot={sh.id} frames={sh.frames} offset={(sh.offset ?? 0) - pre} filter={sh.filter ?? "contrast(1.06) saturate(1.1)"} />
            </CutLayer>
          </Sequence>
        );
      })}
    </Shake>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 150 + 15, fps, config: { damping: 12, stiffness: 200 } });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 60% at 50% 55%, #10233d 0%, #050a14 60%, #000 100%)" }}>
      <Particles kind="snow" count={90} seed="end" speed={0.25} opacity={0.5} color="#cfe3ff" />
      <Headline at={8} out={170} y={0.3} lines={[{ t: "AGAR EARTH", size: 140 }, { t: "RUK JAAYE?", size: 160, c: "#ffd21f" }]} />
      <div style={{ position: "absolute", top: 1120, left: 0, right: 0, textAlign: "center", opacity: interpolate(f, [40, 55], [0, 1], cl) }}>
        <div style={{ fontFamily: FONT.sub, fontWeight: 900, fontSize: 54, letterSpacing: 4, color: "#fff", WebkitTextStroke: "7px #000", paintOrder: "stroke fill" }}>
          FOLLOW FOR MORE
        </div>
        <div style={{ fontFamily: FONT.title, fontSize: 96, color: "#7fd4ff", WebkitTextStroke: "9px #000", paintOrder: "stroke fill", marginTop: 8,
          transform: `scale(${interpolate(s, [0, 1], [1, 1.08])})` }}>
          "WHAT IF?"
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** "Agar Earth ruk jaaye?" — 90 s Indian-context version (New Delhi + Mumbai + Thar + Ladakh), all plates rendered in Blender. */
export const Earth90: React.FC<{ audio?: boolean }> = ({ audio = true }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence from={0} durationInFrames={BEATS.endCard + 12} name="Shots"><Shots /></Sequence>
      <Sequence from={BEATS.endCard - 12} durationInFrames={TOTAL - BEATS.endCard + 12} name="EndCard">
        <AbsoluteFill style={{ opacity: interpolate(f, [BEATS.endCard - 12, BEATS.endCard + 12], [0, 1], cl) }}><EndCard /></AbsoluteFill>
      </Sequence>
      <CutLight cuts={CUTS} />
      {/* compositing: gale streaks, dust, sea spray, heat, snow */}
      <Sequence from={627} durationInFrames={438}><Particles kind="streaks" count={40} seed="wind" speed={1.2} opacity={0.45} /></Sequence>
      <Sequence from={927} durationInFrames={138}><Particles kind="dust" count={12} seed="wall" speed={1.6} opacity={0.5} color="#b8946a" /></Sequence>
      <Sequence from={1131} durationInFrames={98}><Particles kind="rain" count={120} seed="spray" speed={1.3} dir={1} opacity={0.55} /></Sequence>
      {[[1683, 60], [1791, 96]].map(([at, d]) => (
        <Sequence key={at} from={at} durationInFrames={d}>
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,120,30,0.55) 0%, rgba(255,160,70,0.35) 45%, rgba(210,100,30,0.45) 100%)", mixBlendMode: "multiply" }} />
          <AbsoluteFill style={{ background: "radial-gradient(circle at 55% 8%, rgba(255,250,225,0.95) 0%, rgba(255,200,110,0.5) 14%, rgba(255,120,30,0) 42%)", mixBlendMode: "screen" }} />
          <Particles kind="embers" count={60} seed={`heat${at}`} speed={0.8} opacity={0.6} />
        </Sequence>
      ))}
      <Sequence from={1743} durationInFrames={48}><Particles kind="snow" count={110} seed="snowL" speed={1} opacity={0.8} /></Sequence>
      <Sequence from={1887} durationInFrames={171}><Particles kind="snow" count={140} seed="snowD" speed={0.9} opacity={0.85} /></Sequence>
      <Flash at={BEATS.freeze} color="#dff0ff" peak={0.5} decay={5} />
      <Flash at={BEATS.groundStop} color="#ffffff" peak={0.6} decay={5} />
      <Flash at={BEATS.waveHit} color="#e8f4f6" peak={1} decay={8} />
      <Flash at={BEATS.finalHit} color="#ffffff" peak={0.7} decay={6} />
      {/* minimal science text */}
      <Headline at={BEATS.title} out={146} y={0.1} lines={[{ t: "AGAR EARTH", size: 120 }, { t: "RUK JAAYE?", size: 140, c: "#ffd21f" }]} />
      <SpeedCounter90 at={448} delhi={BEATS.delhiSpeed} eq={BEATS.eqSpeed} out={590} />
      <Sequence from={1398} durationInFrames={180}><OrbitLabelsSeq /></Sequence>
      <StrikeLine at={1408} strike={BEATS.strike} out={1470} />
      <Headline at={BEATS.oneYear} out={1572} y={0.8} lines={[{ t: "1 DIN = 1 SAAL", size: 120, c: "#ffd21f" }]} />
      <SideLabels dayAt={BEATS.sixDay} nightAt={BEATS.sixNight} out={1680} />
      {SHOTS.filter((s) => s.tag).map((s) => (
        <Sequence key={s.id + "tag"} from={s.from} durationInFrames={Math.min(75, s.to - s.from)}><Place text={s.tag!} dur={Math.min(75, s.to - s.from)} /></Sequence>
      ))}
      <Fade from={BEATS.black - 14} to={BEATS.black} />
      <Sequence from={0} durationInFrames={BEATS.endCard - 6} name="Captions"><Captions /></Sequence>
      {audio && <Audio src={staticFile("earth90/audio/final_mix.wav")} />}
    </AbsoluteFill>
  );
};

const OrbitLabelsSeq: React.FC = () => {
  const f = useCurrentFrame();
  return <OrbitLabels shotFrame={f} />;
};
