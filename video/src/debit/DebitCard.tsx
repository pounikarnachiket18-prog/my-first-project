// "अपना कार्ड कभी स्वाइप मत कीजिए" — JUST KNOW IT, 1080×1920 @ 30 fps.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Html5Audio, Sequence, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { loadLocalFonts } from "./fonts";
import { loadCassettePhoto } from "./tex";
import { SHOTS, ramp } from "./timeline";
import { SHOT_COMPONENTS } from "./shots";
import { Watermark } from "./overlays";

const ready = () =>
  Promise.all([
    loadLocalFonts(),
    document.fonts.load("700 40px 'JetBrains Mono'"),
    loadCassettePhoto(staticFile("debit/cassette_photo.jpg")),
  ]);

/** quick blur-in / blur-out at every cut, like the reference's soft whip cuts */
const CutBlur: React.FC<{ len: number; children: React.ReactNode; first: boolean; last: boolean }> = ({ len, children, first, last }) => {
  const f = useCurrentFrame();
  const inB = first ? 0 : 1 - ramp(f, 0, 6);
  const outB = last ? 0 : ramp(f, len - 4, len);
  const b = Math.max(inB, outB);
  return <AbsoluteFill style={{ filter: b > 0.01 ? `blur(${b * 18}px) brightness(${1 + b * 0.15})` : undefined }}>{children}</AbsoluteFill>;
};

const Shot: React.FC<{ id: string; len: number; first: boolean; last: boolean }> = ({ id, len, first, last }) => {
  const f = useCurrentFrame();
  const C = SHOT_COMPONENTS[id];
  return (
    <CutBlur len={len} first={first} last={last}>
      <C f={f} />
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
      {SHOTS.filter((s) => !only || s.id === only).map((s, i, arr) => (
        <Sequence key={s.id} from={s.from} durationInFrames={s.to - s.from} name={s.id}>
          <Shot id={s.id} len={s.to - s.from} first={i === 0} last={i === arr.length - 1} />
        </Sequence>
      ))}
      {/* subtle filmic vignette */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.35) 100%)", pointerEvents: "none" }} />
      <Watermark />
      {audio && <Html5Audio src={staticFile("debit/mix.wav")} />}
    </AbsoluteFill>
  );
};
