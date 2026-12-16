import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";

const WEIGHTS = [500, 600, 700, 800, 900];
export const FONT = "Montserrat";

let loading: Promise<void> | null = null;
const loadAll = () => {
  if (!loading) {
    loading = Promise.all(
      WEIGHTS.map((w) =>
        new FontFace(FONT, `url(${staticFile(`fonts/montserrat-latin-${w}-normal.woff2`)}) format("woff2")`, {
          weight: String(w),
          style: "normal",
        })
          .load()
          .then((f) => {
            document.fonts.add(f);
          })
      )
    ).then(() => undefined);
  }
  return loading;
};

// Hold each frame until Montserrat is loaded (called inside the composition, not at import time).
export const useFonts = () => {
  const [handle] = useState(() => delayRender("Loading Montserrat"));
  useEffect(() => {
    loadAll()
      .then(() => continueRender(handle))
      .catch((e) => {
        console.error(e);
        continueRender(handle);
      });
  }, [handle]);
};
