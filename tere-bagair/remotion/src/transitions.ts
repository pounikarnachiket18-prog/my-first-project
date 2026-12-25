// How each shot is entered. Every join is motivated by the camera or by something in the scene; no two neighbours use the same one.
export type Join =
  | {kind: "whip"; x: number; y: number}      // both shots slide as one strip in the direction the camera is already moving
  | {kind: "push"; dir: 1 | -1}               // one continuous move through the cut: forward (1) or back (-1)
  | {kind: "spin"; deg: number}               // the rotation carries over
  | {kind: "wipe"; item: "silk" | "curtain" | "pillar" | "petal" | "rose" | "marigold" | "lilac"; flip?: boolean; tone?: string} // a 3D object hides the cut
  | {kind: "light"; color: string}            // a lamp, the sun or a lantern flares over the lens
  | {kind: "melt"; frames: number}            // matched dissolve, only where shapes or water carry over
  | {kind: "cut"};                            // a clean cut on a strong accent

const whip = (x: number, y = 0): Join => ({kind: "whip", x, y});
const wipe = (item: "silk" | "curtain" | "pillar" | "petal" | "rose" | "marigold" | "lilac", flip = false, tone?: string): Join => ({kind: "wipe", item, flip, tone});
const push = (dir: 1 | -1 = 1): Join => ({kind: "push", dir});
const spin = (deg: number): Join => ({kind: "spin", deg});
const light = (color: string): Join => ({kind: "light", color});
const melt = (frames: number): Join => ({kind: "melt", frames});

const cut: Join = {kind: "cut"};
const RED = "brightness(.62) saturate(1.15) hue-rotate(-8deg)"; // the film's rose red
export const JOIN: Record<string, Join> = {
  S01: wipe("petal", false, RED), S02: spin(-24), S03: push(), S04: wipe("petal", false, RED), S05: whip(1), S06: wipe("pillar", false, "saturate(.3) brightness(.62)"), S07: push(), S08: whip(0, 1),
  S09: push(), S10: whip(0, -1), S11: spin(26), S12: wipe("silk"), S13: push(), S14: light("#ffc27a"), S15: whip(1), S16: light("#ffb764"),
  S17: melt(12), S18: whip(-1), S19: push(), S20: whip(0, -1), S21: whip(1), S22: wipe("pillar", true), S23: wipe("curtain"), S24: spin(30),
  S25: spin(-34), S26: light("#fff0cf"), S27: wipe("marigold"), S28: melt(8), S29: wipe("rose"), S30: whip(-1), S31: whip(0, 1), S32: wipe("lilac"),
  S33: whip(0, -1), S34: whip(1), S35: push(-1), S36: melt(12), S37: whip(0, 1), S38: spin(36), S39: spin(-30), S40: whip(0, -1),
  S41: light("#ffb35c"), S42: push(-1), S43: whip(0, -1), S44: light("#ffc98a"), S45: push(), S46: melt(12), S47: wipe("rose", true), S48: push(-1),
  S49: light("#ffc27a"), S62: push(), S50: light("#ffb35c"), S63: spin(32), S51: spin(-28), S52: light("#ffb35c"), S64: melt(12), S65: push(-1), S66: push(),
  S53: wipe("marigold"), S67: whip(1), S55: spin(-30), S68: whip(-1), S69: cut, S70: cut, S71: cut, S72: light("#ffb35c"), S58: melt(12), S59: light("#fff0cf"), S60: push(-1), S54: wipe("petal", false, RED),
};
