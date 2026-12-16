import { continueRender, delayRender, staticFile } from "remotion";

const WEIGHTS = [500, 600, 700, 800, 900];
export const FONT = "Montserrat";

const handle = delayRender("Loading Montserrat");
Promise.all(
  WEIGHTS.map((w) => {
    const face = new FontFace(FONT, `url(${staticFile(`fonts/montserrat-latin-${w}-normal.woff2`)}) format("woff2")`, {
      weight: String(w),
      style: "normal",
    });
    return face.load().then((f) => document.fonts.add(f));
  })
)
  .then(() => continueRender(handle))
  .catch((e) => {
    console.error(e);
    continueRender(handle);
  });
