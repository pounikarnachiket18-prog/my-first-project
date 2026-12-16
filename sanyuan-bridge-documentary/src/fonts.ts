import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import poppins from "./data/poppins.json";

const WEIGHTS = [500, 600, 700, 800, 900];
export const FONT = "Montserrat";
// kinetic labels (mindset-mode style): heavy lowercase Poppins
export const KFONT = "Poppins, Montserrat, sans-serif";

let loading: Promise<void> | null = null;
const loadAll = () => {
  if (!loading) {
    loading = Promise.all([
      ...WEIGHTS.map((w) =>
        new FontFace(FONT, `url(${staticFile(`fonts/montserrat-latin-${w}-normal.woff2`)}) format("woff2")`, {
          weight: String(w),
          style: "normal",
        })
          .load()
          .then((f) => {
            document.fonts.add(f);
          })
      ),
      ...(poppins as { file: string; weight: string; range: string }[]).map((p) =>
        new FontFace("Poppins", `url(${staticFile(p.file)}) format("woff2")`, {
          weight: p.weight,
          style: "normal",
          unicodeRange: p.range,
        })
          .load()
          .then((f) => {
            document.fonts.add(f);
          })
      ),
    ]).then(() => undefined);
  }
  return loading;
};

// Hold each frame until the fonts are loaded (called inside the composition, not at import time).
export const useFonts = () => {
  const [handle] = useState(() => delayRender("Loading fonts"));
  useEffect(() => {
    loadAll()
      .then(() => continueRender(handle))
      .catch((e) => {
        console.error(e);
        continueRender(handle);
      });
  }, [handle]);
};
