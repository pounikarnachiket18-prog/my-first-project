import React from "react";
import { AbsoluteFill, Audio, Composition, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import film from "./film.json";
import filmLong from "./film_long.json"; // the two-minute 16:9 cut: same scenes plus five new ones

const { fps, width, height, grade } = film;
type Shot = { id: string; dir: string; prefix: string; frames: number; fade: number; first?: number };

// A shot plays its Blender frames 1:1. No scaling moves or fake camera work happens here.
const Frames: React.FC<{ shot: Shot }> = ({ shot }) => {
  const f = useCurrentFrame();
  const v = useVideoConfig();
  const dir = v.width > v.height ? shot.dir.replace("/", "_wide/") : shot.dir; // the 16:9 cut has its own Blender frames
  const n = Math.min(shot.frames, f + 1) + (shot.first ?? 1) - 1;
  const opacity = shot.fade ? interpolate(f, [0, shot.fade], [0, 1], { extrapolateRight: "clamp" }) : 1;
  return (
    <AbsoluteFill style={{ opacity }}>
      <Img src={staticFile(`${dir}/${shot.prefix}${String(n).padStart(4, "0")}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const Grade: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <AbsoluteFill style={{ filter: `contrast(${grade.contrast}) saturate(${grade.saturate})` }}>{children}</AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 72% at 50% 48%, transparent 60%, rgba(24,14,4,${grade.vignette}) 100%)` }} />
  </AbsoluteFill>
);

const starts = (shots: Shot[]) => {
  let t = 0;
  return shots.map((s) => { const from = t - s.fade; t = from + s.frames; return from; });
};
const total = (shots: Shot[]) => shots.reduce((a, s) => a + s.frames - s.fade, 0);
const testShots = film.test.shots as Shot[];

const TestScene: React.FC = () => {
  const st = starts(testShots);
  return (
    <>
      <Grade>
        {testShots.map((s, i) => (
          <Sequence key={s.id} from={st[i]} durationInFrames={s.frames}><Frames shot={s} /></Sequence>
        ))}
      </Grade>
      {film.test.audio.map((a) => <Audio key={a.file} src={staticFile(a.file)} volume={a.volume} />)}
    </>
  );
};

// Full film: scenes switch from slate to picture as soon as film.json gives them a "shots" list.
type Scene = { n: number; name: string; seconds: number; fadeOut: number; dip?: number; shots?: Shot[] };
const length = (sc: Scene[]) => sc.reduce((a, s) => a + Math.round(s.seconds * fps), 0);
const filmFrames = length(film.film.scenes as Scene[]);
const longFrames = length(filmLong.film.scenes as Scene[]);
const Dip: React.FC<{ d: number; n: number }> = ({ d, n }) => <AbsoluteFill style={{ backgroundColor: "black", opacity: interpolate(useCurrentFrame(), [d - n, d - 2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }} />;
const Film: React.FC<{ long?: boolean }> = ({ long }) => {
  const scenes = (long ? filmLong : film).film.scenes as Scene[];
  const filmFrames = length(scenes);
  let t = 0;
  const end = interpolate(useCurrentFrame(), [filmFrames - 21, filmFrames - 3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Grade>
      {scenes.map((s) => {
        const from = t; const d = Math.round(s.seconds * fps); t += d;
        const st = s.shots ? starts(s.shots) : [];
        return (
          <Sequence key={s.n} from={from} durationInFrames={d}>
            {s.shots ? s.shots.map((x, i) => <Sequence key={x.id} from={st[i]} durationInFrames={x.frames}><Frames shot={x} /></Sequence>) : (
              <AbsoluteFill style={{ background: "#2c3a2a", color: "#efe4cd", justifyContent: "center", alignItems: "center", fontFamily: "Georgia, serif", fontSize: 54, textAlign: "center", padding: 80 }}>
                {s.n}. {s.name}
              </AbsoluteFill>
            )}
            {s.dip ? <Dip d={d} n={s.dip} /> : null}
          </Sequence>
        );
      })}
      <AbsoluteFill style={{ backgroundColor: "black", opacity: end }} />
    </Grade>
  );
};
const FilmWithSound: React.FC<{ long?: boolean }> = ({ long }) => (
  <>
    <Film long={long} />
    {(long ? filmLong : film).film.audio.map((a) => <Audio key={a.file} src={staticFile(a.file)} volume={a.volume} />)}
  </>
);

export const Root: React.FC = () => (
  <>
    <Composition id="TestScene" component={TestScene} durationInFrames={total(testShots)} fps={fps} width={width} height={height} />
    <Composition id="Film" component={FilmWithSound} durationInFrames={filmFrames} fps={film.film.playFps /* every 24 fps frame, played a little quicker; the audio stems are already at this pace */} width={width} height={height} />
    <Composition id="FilmWide" component={FilmWithSound} defaultProps={{ long: true }} durationInFrames={longFrames} fps={film.film.playFps} width={height} height={width} />
  </>
);
