import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import film from "./film.json";

type Shot = (typeof film.shots)[number];
type Props = {dir: string; srcFps: number; slate: boolean};
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const frameAt = (seconds: number, fps: number) => Math.ceil(seconds * fps - 1e-6);

// Hits where the picture itself moves with the accent: a short lens kick, never on every cut.
const KICK: Record<string, number> = {S05: 1, S10: 0.8, S13: 0.6, S20: 0.8, S27: 1, S35: 1.6, S39: 0.8, S43: 1};
// Whip pans: directional smear over the last and first frames around the cut.
const WHIP = new Set(["S05", "S21", "S30"]);
// Light carries across these joins instead of a plain cut.
const DISSOLVE: Record<string, number> = {S17: 8, S38: 6, S46: 6};
const FLARE = new Set(["S26"]);

const Picture: React.FC<{shot: Shot; local: number} & Props> = ({shot, local, dir, srcFps}) => {
  const {fps} = useVideoConfig();
  const t = local / fps;
  const n = Math.min(frameAt(shot.b, srcFps) - 1, Math.max(frameAt(shot.a, srcFps), Math.floor((shot.a + t) * srcFps + 1e-6)));
  return <Img src={staticFile(`${dir}/${shot.id}_${String(n).padStart(4, "0")}.jpg`)} style={{width: "100%", height: "100%", objectFit: "cover"}} />;
};

const ShotView: React.FC<{shot: Shot; next?: Shot; lead: number} & Props> = (p) => {
  const {shot, next, lead} = p;
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const len = frameAt(shot.b, fps) - frameAt(shot.a, fps);
  const local = f - lead;
  const kick = KICK[shot.id] ?? 0;
  const zoom = 1 + kick * 0.035 * Math.exp(-Math.max(0, local) / 3.2);
  const inn = WHIP.has(shot.id) ? interpolate(local, [0, 4], [1, 0], clamp) : 0;
  const out = next && WHIP.has(next.id) ? interpolate(local, [len - 4, len], [0, 1], clamp) : 0;
  const smear = Math.max(inn, out);
  const x = (out * out - inn * inn) * -34;
  const opacity = lead ? interpolate(f, [0, lead * 2], [0, 1], clamp) : 1;
  return (
    <AbsoluteFill style={{opacity, overflow: "hidden"}}>
      <svg width="0" height="0"><filter id={`w${shot.id}`} x="-20%" width="140%"><feGaussianBlur stdDeviation={`${smear * 46} 0`} /></filter></svg>
      <AbsoluteFill style={{transform: `translateX(${x}%) scale(${zoom * (1 + smear * 0.7)})`, filter: smear > 0.01 ? `url(#w${shot.id})` : undefined}}>
        <Picture {...p} local={Math.max(0, local)} />
      </AbsoluteFill>
      {FLARE.has(shot.id) ? <AbsoluteFill style={{background: "radial-gradient(circle at 70% 25%, #fff3d8, #ffcf8a88 45%, transparent 75%)", opacity: interpolate(local, [0, 9], [0.95, 0], clamp), mixBlendMode: "screen"}} /> : null}
    </AbsoluteFill>
  );
};

const Finish: React.FC = () => {
  const f = useCurrentFrame();
  const {fps, durationInFrames: d} = useVideoConfig();
  const seed = (f * 37) % 97;
  return (
    <>
      <AbsoluteFill style={{background: "radial-gradient(ellipse at 50% 48%, transparent 58%, rgba(10,4,12,.34) 100%)"}} />
      <svg width="100%" height="100%" style={{position: "absolute", opacity: 0.055, mixBlendMode: "overlay"}}><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#grain)" /></svg>
      <AbsoluteFill style={{background: "#120a0c", opacity: interpolate(f, [0, 9], [1, 0], clamp) + interpolate(f, [d - 0.6 * fps, d - 1], [0, 1], clamp)}} />
    </>
  );
};

const Slate: React.FC = () => {
  const f = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const s = film.shots.find((q) => f / fps >= q.a - 1e-6 && f / fps < q.b);
  return s ? <div style={{position: "absolute", left: width * 0.025, bottom: width * 0.025, font: `600 ${width * 0.026}px sans-serif`, color: "#fff", background: "rgba(0,0,0,.45)", padding: "3px 8px", borderRadius: 4}}>{s.id} · {(f / fps).toFixed(1)} s</div> : null;
};

export const Film: React.FC<Props> = (p) => {
  const {fps, durationInFrames: d} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: "#120a0c"}}>
      {film.shots.map((shot, i) => {
        const a = frameAt(shot.a, fps);
        const lead = DISSOLVE[shot.id] ?? 0;
        const next = film.shots[i + 1];
        const tail = next ? (DISSOLVE[next.id] ?? 0) : 0;
        return (
          <Sequence key={shot.id} name={`${shot.id} ${shot.title}`} from={a - lead} durationInFrames={frameAt(shot.b, fps) - a + lead + tail}>
            <ShotView {...p} shot={shot} next={next} lead={lead} />
          </Sequence>
        );
      })}
      <Finish />
      {p.slate ? <Slate /> : null}
      <Audio src={staticFile("song.mp3")} volume={(f) => interpolate(f, [d - 0.8 * fps, d - 1], [1, 0], clamp)} />
    </AbsoluteFill>
  );
};
