// Shared look for the SMS suffix reel.
export const COL = {
  G: "#4C9BFF",
  P: "#FF8C2B",
  S: "#B07CFF",
  T: "#2FE08A",
  red: "#FF3B3B",
  bg: "#04060B",
  card: "rgba(26,28,34,0.94)",
  text: "#F2F4F8",
  sub: "#A9AFBC",
} as const;

export type Cat = "G" | "P" | "S" | "T";

export const WORD: Record<Cat, string> = {
  G: "GOVERNMENT",
  P: "PROMOTIONAL",
  S: "SERVICE",
  T: "TRANSACTIONAL",
};

export const DISPLAY = "'Inter Display', 'Inter', sans-serif";
export const SANS = "'Inter', sans-serif";
export const MONO = "'JetBrains Mono', monospace";

export const FPS = 30;
export const TOTAL = 2250; // 75 s

// Scene boundaries (frames). Captions use the same table.
export const SEG = {
  hook: [0, 150],
  inbox: [150, 450],
  tiles: [450, 540],
  question: [540, 630],
  anatomy: [630, 810],
  G: [810, 1080],
  P: [1080, 1230],
  S: [1230, 1410],
  T: [1410, 1560],
  recap: [1560, 1800],
  warning: [1800, 2010],
  cta: [2010, 2250],
} as const;
