import {Composition} from "remotion";
import {Film} from "./Film";
import film from "./film.json";

const frames = Math.floor(film.dur * film.fps);
export const Root = () => (
  <>
    <Composition id="Film" component={Film} width={720} height={1280} fps={film.fps} durationInFrames={frames} defaultProps={{dir: "frames/final", srcFps: 15, pad: 4, slate: false}} />
    <Composition id="Preview" component={Film} width={540} height={960} fps={film.fps} durationInFrames={frames} defaultProps={{dir: "frames/preview", srcFps: 8, pad: 0, slate: true}} />
  </>
);
