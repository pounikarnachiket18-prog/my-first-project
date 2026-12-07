import React from "react";
import { AbsoluteFill, Sequence, Audio, staticFile, useCurrentFrame, getStaticFiles } from "remotion";
import { FrameSeq, Grade, Callout, Pulse, Note, DemoTag, Logo } from "../components/Overlays";
import { SectionCount } from "../components/Counting";
import { BigNum, CardBg, Confetti, CountGrid, EndCard, FlyWord, K, Pixel, Pop, Typed, ip, whip } from "../components/Kinetic";
import { loadFonts, clamp01 } from "../theme";
import { Cover } from "./Cover";
import sh01 from "../../public/data/sh01.json";
import sh02 from "../../public/data/sh02.json";
import sh03 from "../../public/data/sh03.json";
import sh04 from "../../public/data/sh04.json";
import sh05 from "../../public/data/sh05.json";

type A3 = [number, number, number];
const at = (track: number[][], f: number) => track[Math.max(0, Math.min(track.length - 1, f))] as A3;

/**
 * Edit decision list (absolute frames @30 fps), cut to the user's ElevenLabs take
 * (audio/narration/elevenlabs/vo_script1_saanvik.mp3, 53.55 s). See documentation/storyboard.md.
 * Each Blender shot plays from its own frame 1.
 */
export const EDL = {
  sh01: [0, 285], //     0.0– 9.5  "कभी आपने ... box notice किए हैं? ... boss!"
  sh02: [285, 60], //    9.5–11.5  "इसे technical भाषा में कहते हैं..."
  title: [345, 75], //  11.5–14.0  "Axle Counter"
  sh03: [420, 120], //  14.0–18.0  "इसका sensor सीधे पटरी पर लगा होता है"
  axle: [540, 60], //   18.0–20.0  "काम सिर्फ़ एक — हर axle को गिनना"
  sh04: [600, 150], //  20.0–25.0  "जब भी पहिया ... count एक बढ़ जाता है" (detect at 23.3 s)
  sh05: [750, 245], //  25.0–33.2  Point A ... Point B
  hudA: [995, 95], //   33.2–36.3  "दोनों गिनती बराबर? ... section clear"
  sh06g: [1090, 38], // 36.3–37.6
  hudB: [1128, 132], // 37.6–42.0  "एक भी axle का फ़र्क़ ... clear नहीं माना जाता"
  sh06r: [1260, 56], // 42.0–43.9  "और signal लाल ही रहता है"
  sh07: [1316, 109], // 43.9–47.5  "यानी आपके हर सफ़र के पीछे ... technology"
  sh08: [1425, 115], // 47.5–51.3  "notice किया था? Comment में लिखो..."
  end: [1520, 100], //  50.7–54.0  "Just Know It को follow करो"
} as const;
export const TOTAL = 1620;
const CUTS = [285, 345, 420, 540, 600, 750, 995, 1090, 1128, 1260, 1316, 1425, 1520];

let STEP = 1;
const Shot: React.FC<{ id: keyof typeof EDL; dir: string; children?: React.ReactNode }> = ({ id, dir, children }) => {
  const [from, dur] = EDL[id];
  return (
    <Sequence from={from} durationInFrames={dur} name={id}>
      <FrameSeq dir={dir} shot={id} frames={300} step={STEP} />
      {children}
    </Sequence>
  );
};

/** graphic-only scene */
const Card: React.FC<{ id: keyof typeof EDL; children?: React.ReactNode }> = ({ id, children }) => {
  const [from, dur] = EDL[id];
  return (
    <Sequence from={from} durationInFrames={dur} name={id}>
      {children}
    </Sequence>
  );
};

/** fade a group in/out inside its parent sequence */
const Fade: React.FC<{ from: number; to: number; children: React.ReactNode; n?: number }> = ({ from, to, children, n = 6 }) => {
  const f = useCurrentFrame();
  if (f < from || f > to) return null;
  return <AbsoluteFill style={{ opacity: clamp01((f - from) / n) * clamp01((to - f) / n), pointerEvents: "none" }}>{children}</AbsoluteFill>;
};

const Anchored: React.FC<{ track: number[][]; render: (a: A3) => React.ReactNode }> = ({ track, render }) => {
  const f = useCurrentFrame();
  return <>{render(at(track, f))}</>;
};

/** count-up helper for the evaluator cards */
const useCount = (target: number, a: number, b: number) => Math.round(target * ip(useCurrentFrame(), [a, b], [0, 1]));

const Compare: React.FC<{ inT: number; outT: number; dark: boolean }> = ({ inT, outT, dark }) => {
  const vin = useCount(inT, 8, 46);
  const vout = useCount(outT, 14, 52);
  const done = useCurrentFrame() > 54;
  const ink = dark ? "#fff" : K.ink;
  const cell = 34;
  const gw = 8 * cell + 7 * cell * 0.16;
  const gx = [110, W0 - 110 - gw];
  return (
    <>
      <BigNum v={vin} x={gx[0] + gw / 2 - 210} y={470} label="IN · A" labelColor={ink} color={dark ? "#fff" : K.red} />
      <BigNum v={vout} x={gx[1] + gw / 2 - 210} y={470} label="OUT · B" labelColor={ink} color={inT === outT ? (dark ? "#fff" : K.red) : K.red} />
      <CountGrid total={inT} value={vin} cols={8} cell={cell} x={gx[0]} y={800} color={dark ? "#fff" : K.red} dark={dark} />
      <CountGrid total={inT} value={vout} cols={8} cell={cell} x={gx[1]} y={800} color={K.red} dark={dark} missing={inT === outT ? -1 : inT - 1} />
      {done ? (
        <Pop at={55} ox={540} oy={630}>
          <svg width={140} height={140} viewBox="0 0 100 100" style={{ position: "absolute", left: 470, top: 560 }}>
            <rect x={12} y={28} width={76} height={14} rx={5} fill={inT === outT ? K.green : K.red} />
            <rect x={12} y={58} width={76} height={14} rx={5} fill={inT === outT ? K.green : K.red} />
            {inT === outT ? null : <rect x={43} y={4} width={14} height={92} rx={5} fill={K.red} transform="rotate(28 50 50)" />}
          </svg>
        </Pop>
      ) : null}
    </>
  );
};
const W0 = 1080;

export const AxleCounter: React.FC<{ frames?: string; step?: number }> = ({ frames = "renders", step = 1 }) => {
  loadFonts();
  STEP = step;
  const f = useCurrentFrame();
  const hasVO = getStaticFiles().some((s) => s.name === "audio/vo.mp3");
  const dir = frames;
  const wp = Math.max(...CUTS.map((c) => whip(f, c, 4)));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter: wp > 0.02 ? `blur(${wp * 9}px) brightness(${1 + wp * 0.35})` : undefined, transform: `scale(${1 + wp * 0.05})` }}>
        {/* 01 — the box + train passing */}
        <Shot id="sh01" dir={dir}>
          <Fade from={10} to={122}>
            <Typed lines={[[{ t: "कभी ये " }, { t: "box", hl: "circle" }], [{ t: "notice किया?" }]]} start={12} cps={11} y={300} color="#fff" shadow cursorUntil={118} size={92} />
          </Fade>
          <Anchored
            track={sh01.anchors.cabinet}
            render={(a) => <Callout anchor={a} title="TRACKSIDE ELECTRONIC UNIT" sub="Part of the axle-counter system" start={124} end={232} dy={-330} dx={40} />}
          />
          <Fade from={234} to={285}>
            <Typed lines={[[{ t: "मामूली डिब्बा?", hl: "strike" }], [{ t: "नहीं, " }, { t: "boss!", hl: "box" }]]} start={236} cps={20} y={300} color="#fff" shadow size={96} hlDelay={1} />
          </Fade>
        </Shot>
        {/* 02 — cable from the cabinet to the rail */}
        <Shot id="sh02" dir={dir}>
          <Anchored
            track={sh02.anchors.cable}
            render={(a) => <Callout anchor={a} title="CABLE TO THE RAIL" sub="Links the trackside unit to the axle detector" start={2} end={60} dy={-420} dx={-60} />}
          />
        </Shot>
        {/* title — letters fly in, "counter" boxed */}
        <Card id="title">
          <CardBg tone="light" />
          <Confetti n={24} seed={2} />
          <Typed lines={[[{ t: "technical नाम:" }]]} start={0} cps={26} y={560} size={60} weight={700} cursorUntil={16} />
          <FlyWord text="axle" start={12} y={680} size={200} />
          <FlyWord text="counter" start={22} y={900} size={180} box boxAt={44} seed={11} />
          <Pop at={34} ox={540} oy={1360}>
            <Pixel name="wheelset" px={20} x={540} y={1360} bob={8} />
          </Pop>
        </Card>
        {/* 03 — rail-mounted detector */}
        <Shot id="sh03" dir={dir}>
          <Fade from={4} to={116}>
            <Typed lines={[[{ t: "sensor = " }, { t: "पटरी पर", hl: "box" }]]} start={6} cps={16} y={300} color="#fff" shadow size={84} />
          </Fade>
          <Anchored
            track={sh03.anchors.detector}
            render={(a) => <Callout anchor={a} title="AXLE DETECTOR" sub="Clamped to the rail · senses every passing wheel" start={20} end={118} dy={-520} dx={-80} />}
          />
        </Shot>
        {/* axle card — one job */}
        <Card id="axle">
          <CardBg tone="dark" />
          <Typed lines={[[{ t: "काम सिर्फ़ एक:" }]]} start={0} cps={24} y={520} size={80} color="#fff" cursorUntil={22} />
          <Pop at={10} ox={540} oy={900}>
            <Pixel name="wheelset" px={24} x={540} y={900} bob={6} />
          </Pop>
          <Typed lines={[[{ t: "हर " }, { t: "axle", hl: "box" }, { t: " गिनना." }]]} start={22} cps={22} y={1130} size={104} color="#fff" hlDelay={0} />
        </Card>
        {/* 04 — tracking + slow-motion detection */}
        <Shot id="sh04" dir={dir}>
          <Anchored track={sh04.anchors.detector} render={(a) => <Pulse anchor={a} at={sh04.detect_frame - 1} />} />
          <Anchored
            track={sh04.anchors.detector}
            render={(a) => <Callout anchor={a} title="AXLE DETECTED" sub="Each wheelset is registered once" start={sh04.detect_frame + 2} end={150} dy={-470} dx={-40} />}
          />
          <Fade from={sh04.detect_frame + 20} to={150}>
            <Typed lines={[[{ t: "count " }, { t: "+1", hl: "box" }]]} start={sh04.detect_frame + 22} cps={18} y={300} color="#fff" shadow size={120} hlDelay={0} />
          </Fade>
          <Note text="SLOW MOTION" start={60} end={118} top={1650} />
        </Shot>
        {/* 05 — monitored section, entry / exit counting */}
        <Shot id="sh05" dir={dir}>
          <SectionCount A={sh05.anchors.A as A3[]} B={sh05.anchors.B as A3[]} counts={sh05.counts} total={sh05.total_axles} />
          <DemoTag text="SIMPLIFIED VISUALISATION" top={1720} />
        </Shot>
        {/* safety logic: counts equal → clear */}
        <Card id="hudA">
          <CardBg tone="light" />
          <Typed lines={[[{ t: "दोनों गिनती " }, { t: "बराबर?", hl: "circle" }]]} start={0} cps={26} y={300} size={80} cursorUntil={40} />
          <Compare inT={48} outT={48} dark={false} />
          <Typed lines={[[{ t: "section " }, { t: "clear.", hl: "greenbox" }]]} start={58} cps={24} y={1340} size={110} hlDelay={0} />
          <DemoTag top={1700} />
        </Card>
        <Shot id="sh06g" dir={dir}>
          <Note text="Signal aspects are set by the interlocking" start={2} end={38} top={1560} />
        </Shot>
        {/* counts differ → not clear */}
        <Card id="hudB">
          <CardBg tone="dark" />
          <Typed lines={[[{ t: "एक भी axle का " }, { t: "फ़र्क़?", hl: "red" }]]} start={0} cps={24} y={300} size={76} color="#fff" cursorUntil={44} />
          <Compare inT={48} outT={47} dark />
          <Typed lines={[[{ t: "section clear", hl: "strike" }], [{ t: "not clear.", hl: "box" }]]} start={64} cps={26} y={1300} size={104} color="#fff" hlDelay={0} />
          <Fade from={96} to={132}>
            <div style={{ position: "absolute", top: 1590, left: 0, right: 0, textAlign: "center", fontFamily: K.font, fontWeight: 700, fontSize: 38, color: "rgba(255,255,255,0.7)" }}>
              count mismatch <span style={{ color: K.red }}>or</span> a fault → not clear
            </div>
          </Fade>
          <DemoTag top={1700} />
        </Card>
        <Shot id="sh06r" dir={dir}>
          <Note text="Not clear → the interlocking keeps the signal at danger" start={2} end={56} top={1560} />
        </Shot>
        {/* 07 — passenger */}
        <Shot id="sh07" dir={dir}>
          <Fade from={2} to={109}>
            <Typed lines={[[{ t: "हर सफ़र के पीछे" }], [{ t: "छोटी-सी " }, { t: "technology.", hl: "box" }]]} start={4} cps={18} y={300} color="#fff" shadow size={84} hlDelay={0} />
          </Fade>
        </Shot>
        {/* 08 — aerial + comment prompt */}
        <Shot id="sh08" dir={dir}>
          <Fade from={2} to={115}>
            <Typed lines={[[{ t: "notice", hl: "circle" }, { t: " किया था?" }]]} start={4} cps={16} y={300} color="#fff" shadow size={92} hlDelay={0} cursorUntil={60} />
            <Pop at={66} ox={540} oy={620}>
              <Pixel name="comment" px={22} x={540} y={620} />
            </Pop>
            <Typed lines={[[{ t: "comment " }, { t: "में लिखो", hl: "box" }]]} start={68} cps={22} y={740} color="#fff" shadow size={84} hlDelay={0} />
          </Fade>
        </Shot>
      </AbsoluteFill>
      <Grade />
      {f < EDL.end[0] ? <Logo /> : null}
      {/* first frames = the Shorts cover (thumbnail) */}
      {f < 3 ? <Cover /> : null}
      {/* end card — follow */}
      <Card id="end">
        <EndSlide />
      </Card>
      {/* audio */}
      <Audio src={staticFile("audio/music.wav")} volume={hasVO ? 0.5 : 0.9} />
      <Audio src={staticFile("audio/sfx.wav")} volume={hasVO ? 0.75 : 1} />
      {hasVO ? <Audio src={staticFile("audio/vo.mp3")} volume={1} /> : null}
    </AbsoluteFill>
  );
};

/** end card slides in over the aerial with a red wipe */
const EndSlide: React.FC = () => {
  const f = useCurrentFrame();
  const wipe = ip(f, [0, 10], [0, 1]);
  return (
    <AbsoluteFill style={{ clipPath: `circle(${wipe * 1300}px at 540px 960px)` }}>
      <EndCard clickAt={58} />
    </AbsoluteFill>
  );
};
