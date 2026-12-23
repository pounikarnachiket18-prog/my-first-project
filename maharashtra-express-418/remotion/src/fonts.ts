import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

export const FONT = "Mukta";
export const SERIF = "Martel";
for (const [w, f] of [["500", "Mukta-Medium"], ["700", "Mukta-Bold"], ["800", "Mukta-ExtraBold"]]) {
  loadFont({family: FONT, url: staticFile(`fonts/${f}.ttf`), weight: w});
}
for (const [w, f] of [["400", "Martel-Regular"], ["700", "Martel-Bold"]]) {
  loadFont({family: SERIF, url: staticFile(`fonts/${f}.ttf`), weight: w});
}
