import {Composition} from "remotion";
import {Film} from "./Film";
import film from "./film.json";

const frames = film.dur * film.fps;
export const Root = () => (
  <>
    <Composition id="Film" component={Film} width={1080} height={1920} fps={film.fps} durationInFrames={frames} defaultProps={{dir: "frames/final", srcFps: 30, pad: 10, slate: false}} />
    <Composition id="Preview" component={Film} width={540} height={960} fps={film.fps} durationInFrames={frames} defaultProps={{dir: "frames/preview", srcFps: 8, pad: 0, slate: true}} />
  </>
);
