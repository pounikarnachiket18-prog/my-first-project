// "अपना कार्ड कभी स्वाइप मत कीजिए" — JUST KNOW IT, 1080×1920 @ 30 fps.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Html5Audio, Sequence, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { loadLocalFonts } from "./fonts";
import { loadCassettePhoto } from "./tex";
import { CUTS, ramp } from "./timeline";
import { SHOT_COMPONENTS } from "./shots";
import { Watermark } from "./overlays";

const ready = () =>
  Promise.all([
    loadLocalFonts(),
    document.fonts.load("700 40px 'JetBrains Mono'"),
    loadCassettePhoto(staticFile("debit/cassette_photo.jpg")),
  ]);

/** push-through cut: the outgoing shot accelerates into the lens, the incoming one settles out of it */
const CutBlur: React.FC<{ len: number; children: React.ReactNode; first: boolean; last: boolean }> = ({ len, children, first, last }) => {
  const f = useCurrentFrame();
  // continuous flow: a short momentum push carries one shot into the next, no flash or hard blur
  const inB = first ? 0 : 1 - ramp(f, 0, 7);
  const outB = last ? 0 : ramp(f, len - 5, len);
  const b = Math.max(inB, outB);
  const scale = 1 + 0.06 * outB * outB + 0.05 * inB * inB;
  return (
    <AbsoluteFill style={{ transform: `scale(${scale})`, filter: b > 0.01 ? `blur(${b * b * 9}px)` : undefined }}>
      {children}
    </AbsoluteFill>
  );
};

/** anamorphic light sweep across each cut: brand orange core, electric-blue fringe */
const CutLight: React.FC = () => {
  const f = useCurrentFrame();
  const cut = CUTS.map((s) => s.from).filter((c) => c > 0 && Math.abs(f - c) <= 8)[0];
  if (cut === undefined) return null;
  const u = (f - cut + 8) / 16;
  const o = Math.sin(Math.PI * u);
  return (
    <AbsoluteFill style={{ mixBlendMode: "screen", pointerEvents: "none", opacity: 0.28 * o }}>
      <div style={{ position: "absolute", left: -600 + 2200 * u, top: -200, width: 520, height: 2400, transform: "rotate(14deg)", background: "linear-gradient(90deg, transparent, rgba(47,123,255,0.35) 30%, rgba(255,138,61,0.9) 50%, rgba(47,123,255,0.35) 70%, transparent)", filter: "blur(40px)" }} />
    </AbsoluteFill>
  );
};

const Shot: React.FC<{ id: string; len: number; srcLen: number; first: boolean; last: boolean }> = ({ id, len, srcLen, first, last }) => {
  const f = useCurrentFrame();
  const C = SHOT_COMPONENTS[id];
  return (
    <CutBlur len={len} first={first} last={last}>
      <C f={(f * srcLen) / len} />
    </CutBlur>
  );
};

export const DebitCard: React.FC<{ only?: string; audio?: boolean }> = ({ only, audio = true }) => {
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender("fonts+images"));
  const [ok, setOk] = useState(false);
  useEffect(() => {
    ready().then(() => {
      setOk(true);
      continueRender(handle);
    });
  }, [continueRender, handle]);
  if (!ok) return null;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {CUTS.filter((s) => !only || s.id === only).map((s, i, arr) => (
        <Sequence key={s.id} from={s.from} durationInFrames={s.to - s.from} name={s.id}>
          <Shot id={s.id} len={s.to - s.from} srcLen={s.srcLen} first={i === 0} last={i === arr.length - 1} />
        </Sequence>
      ))}
      <CutLight />
      {/* grade: cool shadows, warm highlights, gentle filmic vignette */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(20,60,140,0.10), rgba(0,0,0,0) 45%, rgba(255,140,60,0.06))", mixBlendMode: "soft-light", pointerEvents: "none" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 48%, transparent 58%, rgba(0,0,0,0.28) 100%)", pointerEvents: "none" }} />
      <Watermark />
      {audio && <Html5Audio src={staticFile("debit/mix.wav")} />}
    </AbsoluteFill>
  );
};
