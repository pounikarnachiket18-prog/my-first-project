// The cut, in storyboard seconds (docs/02_STORYBOARD.md). Pictures come from manifest.json (final render if it
// exists, else the test frame). move: the slow camera move applied to a still.
export type Move = "push" | "pull" | "driftL" | "driftR" | "down" | "up" | "hold";
export type Fx = "rain" | "fog" | "flashback" | "warm" | "night" | "cool";
export type Shot = {
  id: string; from: number; to: number;
  kind: "still" | "seq" | "clock" | "title";
  src?: string; src2?: string;          // src2: cross-dissolve to this picture over the second half
  move?: Move; fx?: Fx[]; fadeIn?: number; fadeOut?: number;   // fades in seconds
  clock?: [string, string];             // clock time at start and end of the shot, "h:mm:ss"
};

export const SHOTS: Shot[] = [
  // SCENE 1 — तीन हॉर्न का रहस्य
  {id: "1.1", from: 0, to: 2.5, kind: "clock", clock: ["4:11:58", "4:12:00"], move: "push", fx: ["night"], fadeIn: 0.8},
  {id: "1.2", from: 2.5, to: 7, kind: "still", src: "1.2", move: "driftR", fx: ["cool"]},
  {id: "1.3", from: 7, to: 10, kind: "seq", src: "1.3", fx: ["night"]},
  {id: "1.4", from: 10, to: 12, kind: "still", src: "1.4", move: "push", fx: ["night", "fog"]},
  {id: "1.5", from: 12, to: 15, kind: "seq", src: "1.5", fx: ["night"]},
  {id: "1.6", from: 15, to: 18, kind: "still", src: "1.6", move: "push", fx: ["night"]},
  {id: "1.7", from: 18, to: 20, kind: "still", src: "1.7", move: "hold", fx: ["night"]},
  {id: "1.8", from: 20, to: 22, kind: "seq", src: "1.8", fx: ["night"], fadeOut: 0.4},
  // SCENE 2 — नया स्टेशन मास्टर
  {id: "2.1", from: 22, to: 25, kind: "still", src: "2.1", move: "down", fx: ["night"], fadeIn: 0.4},
  {id: "2.2", from: 25, to: 28, kind: "still", src: "2.2", move: "push", fx: ["night"]},
  {id: "2.3", from: 28, to: 30, kind: "still", src: "2.3_red", src2: "2.3_green", move: "hold", fx: ["night", "fog"]},
  {id: "2.4", from: 30, to: 33, kind: "clock", clock: ["3:59:00", "4:12:00"], move: "push", fx: ["night"]},
  {id: "2.5", from: 33, to: 36, kind: "still", src: "2.5", move: "push", fx: ["night", "fog"]},
  {id: "2.6", from: 36, to: 38, kind: "still", src: "2.6", move: "hold", fx: ["night"], fadeOut: 0.4},
  // SCENE 3 — जाँच
  {id: "3.1", from: 38, to: 41, kind: "still", src: "3.1", move: "driftL", fadeIn: 0.4},
  {id: "3.2", from: 41, to: 44, kind: "still", src: "3.2", move: "push"},
  {id: "3.3", from: 44, to: 48, kind: "still", src: "3.3", move: "driftR"},
  {id: "3.4", from: 48, to: 52, kind: "still", src: "3.4", move: "push", fx: ["rain"]},
  {id: "3.5", from: 52, to: 56, kind: "still", src: "3.5a", src2: "3.5b", move: "down", fx: ["rain"], fadeOut: 0.4},
  // SCENE 4 — पत्थर 418 के पास का घर
  {id: "4.1", from: 56, to: 59, kind: "clock", clock: ["3:44:57", "3:45:00"], move: "push", fx: ["night"], fadeIn: 0.4},
  {id: "4.2", from: 59, to: 63, kind: "still", src: "4.2", move: "push", fx: ["night", "fog"]},
  {id: "4.3", from: 63, to: 66, kind: "still", src: "4.3", move: "push", fx: ["night"]},
  {id: "4.4", from: 66, to: 70, kind: "still", src: "4.4", move: "push", fx: ["night", "fog"]},
  {id: "4.5", from: 70, to: 73, kind: "seq", src: "4.5", fx: ["night"]},
  {id: "4.6", from: 73, to: 76, kind: "still", src: "4.6", move: "push", fx: ["night"]},
  {id: "4.7", from: 76, to: 78, kind: "still", src: "4.7", move: "hold", fx: ["night"], fadeOut: 0.5},
  // SCENE 5 — माधव का सच
  {id: "5.1", from: 78, to: 82, kind: "still", src: "5.1", move: "push", fx: ["warm"], fadeIn: 0.5},
  {id: "5.2", from: 82, to: 86, kind: "still", src: "5.2", move: "driftR"},
  {id: "5.3", from: 86, to: 90, kind: "still", src: "5.3", move: "push", fx: ["flashback"], fadeIn: 0.3},
  {id: "5.4", from: 90, to: 93, kind: "still", src: "5.4", move: "hold", fx: ["flashback"]},
  {id: "5.5", from: 93, to: 97, kind: "still", src: "5.5", move: "pull", fx: ["flashback"]},
  {id: "5.6", from: 97, to: 100, kind: "still", src: "5.6", move: "hold", fx: ["flashback"], fadeOut: 0.8},
  // SCENE 6 — वादा
  {id: "6.1", from: 100, to: 104, kind: "still", src: "6.1", move: "push", fx: ["cool"], fadeIn: 0.5},
  {id: "6.2", from: 104, to: 107, kind: "still", src: "6.2", move: "hold", fx: ["cool"]},
  {id: "6.3", from: 107, to: 110, kind: "still", src: "6.3", move: "driftL", fx: ["cool"]},
  {id: "6.4", from: 110, to: 114, kind: "still", src: "6.4", move: "push", fx: ["warm"]},
  {id: "6.5", from: 114, to: 118, kind: "still", src: "6.5", move: "push", fadeOut: 0.4},
  // SCENE 7 — माँ-बाप का सच
  {id: "7.1", from: 118, to: 121, kind: "still", src: "7.1", move: "driftR", fx: ["rain"], fadeIn: 0.4},
  {id: "7.2", from: 121, to: 129, kind: "still", src: "7.2", move: "push", fx: ["rain"]},
  {id: "7.3", from: 129, to: 136, kind: "still", src: "7.3", move: "push", fx: ["rain"], fadeOut: 0.5},
  // SCENE 8 — तीन दोस्तों का मिलन
  {id: "8.1", from: 136, to: 139, kind: "still", src: "8.1", move: "up", fx: ["warm"], fadeIn: 0.5},
  {id: "8.2", from: 139, to: 143, kind: "still", src: "8.2", move: "push", fx: ["warm"]},
  {id: "8.3", from: 143, to: 147, kind: "still", src: "8.3", move: "push", fx: ["warm"]},
  {id: "8.4", from: 147, to: 150, kind: "still", src: "8.4", move: "hold", fx: ["warm"]},
  {id: "8.5", from: 150, to: 153, kind: "still", src: "8.5", move: "push", fx: ["warm"]},
  {id: "8.6", from: 153, to: 156, kind: "still", src: "8.6", move: "hold", fx: ["warm"]},
  {id: "8.7", from: 156, to: 160, kind: "still", src: "8.7", move: "pull", fx: ["warm"], fadeOut: 0.5},
  // SCENE 9 — आख़िरी तीन हॉर्न
  {id: "9.1", from: 160, to: 162, kind: "clock", clock: ["4:11:58", "4:12:00"], move: "push", fx: ["night"], fadeIn: 0.4},
  {id: "9.2", from: 162, to: 166, kind: "still", src: "9.2", move: "driftR", fx: ["warm"]},
  {id: "9.3", from: 166, to: 169, kind: "still", src: "9.3", move: "push", fx: ["warm"]},
  {id: "9.4", from: 169, to: 172, kind: "still", src: "9.4", move: "push", fx: ["warm"]},
  {id: "9.5", from: 172, to: 175, kind: "still", src: "9.5", move: "hold", fx: ["warm"]},
  {id: "9.6", from: 175, to: 181, kind: "seq", src: "9.6", fx: ["warm"]},
  {id: "9.7", from: 181, to: 185, kind: "still", src: "9.7", move: "pull", fx: ["warm"], fadeOut: 0.8},
  {id: "9.8", from: 185, to: 190, kind: "title"},
];
export const FPS = 30;
export const DURATION_S = 190;
