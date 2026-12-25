import {AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import film from "./film.json";
import {JOIN, type Join} from "./transitions";

type Shot = (typeof film.shots)[number];
type Props = {dir: string; srcFps: number; pad: number; slate: boolean};
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const frameAt = (seconds: number, fps: number) => Math.ceil(seconds * fps - 1e-6);
const WIPE = 18; // frames in a rendered wipe, the cut hides under frame 9
const HANDLE = 10; // frames of either shot available on the far side of its cut

const HIT: Record<string, number> = {S05: 1, S10: 0.8, S27: 1, S35: 1.6, S39: 0.8, S43: 1};

const Picture: React.FC<{shot: Shot; local: number} & Props> = ({shot, local, dir, srcFps, pad}) => {
  const {fps} = useVideoConfig();
  const p = Math.round((pad * srcFps) / fps);
  const n = Math.min(frameAt(shot.b, srcFps) - 1 + p, Math.max(frameAt(shot.a, srcFps) - p, Math.floor((shot.a + local / fps) * srcFps + 1e-6), 0));
  return <Img src={staticFile(`${dir}/${shot.id}_${String(n).padStart(4, "0")}.jpg`)} style={{width: "100%", height: "100%", objectFit: "cover", display: "block"}} />;
};

type Pose = {x: number; y: number; scale: number; rot: number; blurX: number; blurY: number; opacity: number; visible: boolean; mask?: string};
const still: Pose = {x: 0, y: 0, scale: 1, rot: 0, blurX: 0, blurY: 0, opacity: 1, visible: true};

// d: frames from the cut (negative before it). side: "out" for the leaving shot, "in" for the arriving one.
const pose = (join: Join | undefined, d: number, side: "in" | "out"): Pose => {
  const after = d >= 0;
  const own = side === "in" ? after : !after;
  if (!join) return {...still, visible: own};
  if (join.kind === "whip") {
    const R = 7;
    if (Math.abs(d + 0.5) > R) return {...still, visible: own};
    const k = interpolate(d + 0.5, [-R, R], [0, 1], {...clamp, easing: Easing.bezier(0.7, 0, 0.2, 1)});
    const k2 = interpolate(d - 0.5, [-R, R], [0, 1], {...clamp, easing: Easing.bezier(0.7, 0, 0.2, 1)});
    const v = Math.abs(k - k2);
    const lap = 0.32 * 4 * k * (1 - k); // the two shots overlap and feather into each other, so no seam is ever visible
    const at = side === "out" ? -k : (1 - k) - lap * (1 - k);
    const to = join.x > 0 ? "right" : join.x < 0 ? "left" : join.y > 0 ? "bottom" : "top";
    const mask = side === "in" && lap > 0.004 ? `linear-gradient(to ${to}, transparent 0%, black ${lap * 100}%)` : undefined;
    return {...still, x: at * join.x * 100, y: at * join.y * 100, blurX: v * Math.abs(join.x) * 0.17, blurY: v * Math.abs(join.y) * 0.17, mask};
  }
  if (join.kind === "spin") {
    const R = 8;
    const k = side === "out" ? interpolate(d + 1, [-R, 0], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)}) : interpolate(d, [0, R], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
    return {...still, visible: own, rot: (side === "out" ? 1 : -1) * k * join.deg, scale: 1 + k * 0.3};
  }
  if (join.kind === "push") {
    // forward: the leaving shot rushes past the lens and clears over the arriving one, which is already moving. back: the reverse
    const melt = interpolate(d + 0.5, [-3, 3], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
    if (side === "out") return {...still, visible: d < 3, scale: join.dir === 1 ? 1 + 0.9 * interpolate(d, [-9, 3], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)}) : 1};
    const settle = interpolate(d, [-3, 14], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
    return {...still, visible: d >= -3, opacity: melt, scale: join.dir === 1 ? 1 + 0.10 * Math.sin(Math.PI * Math.sqrt(1 - settle)) : 1 + settle * 0.6};
  }
  if (join.kind === "melt") {
    const R = join.frames / 2;
    return {...still, visible: side === "in" ? d >= -R : d < R, opacity: side === "in" ? interpolate(d + 0.5, [-R, R], [0, 1], clamp) : 1};
  }
  return {...still, visible: own};
};

const ShotView: React.FC<{shot: Shot; next?: Shot; lead: number} & Props> = (p) => {
  const {shot, next, lead} = p;
  const f = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const len = frameAt(shot.b, fps) - frameAt(shot.a, fps);
  const local = f - lead;
  const a = pose(JOIN[shot.id], local, "in");
  const b = next ? pose(JOIN[next.id], local - len, "out") : still;
  if (!a.visible || !b.visible) return null;
  const hit = 1 + (HIT[shot.id] ?? 0) * 0.03 * Math.exp(-Math.max(0, local) / 3.2);
  const bx = Math.max(a.blurX, b.blurX) * width;
  const by = Math.max(a.blurY, b.blurY) * width;
  const scale = a.scale * b.scale * hit;
  const rot = a.rot + b.rot;
  const tiles = scale < 0.999 || Math.abs(rot) > 0.01;
  const id = `m${shot.id}`;
  return (
    <AbsoluteFill style={{opacity: a.opacity, overflow: "hidden"}}>
      {bx + by > 0.4 ? <svg width="0" height="0" style={{position: "absolute"}}><filter id={id} x="-15%" y="-15%" width="130%" height="130%"><feGaussianBlur stdDeviation={`${bx} ${by}`} edgeMode="duplicate" /></filter></svg> : null}
      <AbsoluteFill style={{transform: `translate(${a.x + b.x}%, ${a.y + b.y}%) rotate(${rot}deg) scale(${scale})`, filter: bx + by > 0.4 ? `url(#${id})` : undefined, maskImage: a.mask, WebkitMaskImage: a.mask}}>
        {tiles ? [-1, 0, 1].flatMap((i) => [-1, 0, 1].filter((j) => i || j).map((j) => (
          <AbsoluteFill key={`${i}${j}`} style={{transform: `translate(${i * 99.9}%, ${j * 99.9}%) scale(${i ? -1 : 1}, ${j ? -1 : 1})`}}><Picture {...p} local={local} /></AbsoluteFill>
        ))) : null}
        <AbsoluteFill><Picture {...p} local={local} /></AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Over: React.FC<{join: Join}> = ({join}) => {
  const f = useCurrentFrame();
  if (join.kind === "wipe") return <Img src={staticFile(`wipes/${join.item}_${String(Math.min(WIPE - 1, f)).padStart(2, "0")}.png`)} style={{width: "100%", height: "100%", transform: join.flip ? "scaleX(-1)" : undefined, filter: join.tone}} />;
  if (join.kind === "light") {
    const k = interpolate(f, [0, WIPE / 2, WIPE], [0, 1, 0], {...clamp, easing: Easing.inOut(Easing.quad)});
    const r = interpolate(f, [0, WIPE], [20, 80], clamp);
    return <AbsoluteFill style={{opacity: k, background: `radial-gradient(circle at ${r}% 42%, #fffaf0 0%, ${join.color} 38%, ${join.color}dd 70%, ${join.color}aa 100%)`}} />;
  }
  return null;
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
        const lead = i ? HANDLE : 0;
        const next = film.shots[i + 1];
        return (
          <Sequence key={shot.id} name={`${shot.id} ${shot.title}`} from={a - lead} durationInFrames={frameAt(shot.b, fps) - a + lead + (next ? HANDLE : 0)}>
            <ShotView {...p} shot={shot} next={next} lead={lead} />
          </Sequence>
        );
      })}
      {film.shots.map((shot) => {
        const join = JOIN[shot.id];
        return join && (join.kind === "wipe" || join.kind === "light") ? (
          <Sequence key={shot.id} name={`${join.kind} into ${shot.id}`} from={frameAt(shot.a, fps) - WIPE / 2} durationInFrames={WIPE}><Over join={join} /></Sequence>
        ) : null;
      })}
      <Finish />
      {p.slate ? <Slate /> : null}
      <Audio src={staticFile("crackers.wav")} volume={0.7} />
      <Audio src={staticFile("song.mp3")} volume={(f) => interpolate(f, [d - 0.8 * fps, d - 1], [1, 0], clamp)} />
    </AbsoluteFill>
  );
};
