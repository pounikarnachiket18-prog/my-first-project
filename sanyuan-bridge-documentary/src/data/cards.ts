// Callout cards C1-C14: text and timing from production/REFERENCE_ANALYSIS.md section 5,
// panel positions (left edge of the accent bar, top of the panel) measured on the reference
// at each card's mid-time. Text is the reference's, word for word.
export type CardSpec = {
  id: string;
  title: string;
  sub?: string;
  accent: "blue" | "red";
  in: number; // seconds
  out: number;
  x: number;
  y: number;
  scramble?: number; // seconds of digit scramble
  // mindset-mode labels: card tone (light by day, dark by night) and which words get the
  // red box / red circle / red ink. Emphasis only: the words themselves stay the reference's.
  tone?: "light" | "dark" | "red";
  hl?: { in: "title" | "sub"; word: string; kind: "box" | "circle" | "red" }[];
};

export const ACCENT = { blue: "#5FB8D6", red: "#C8402A" };

// in/out are seconds on the original timeline, or inside a re-cut shot's own frame range
// (frame / 30); Main maps them to edit time through the cut list.
const RC = (s: number) => (2200 + s * 30) / 30; // S06R road closing, local seconds
const BD = (s: number) => (2760 + s * 30) / 30; // S08R lift, crack, V, local seconds

export const CARDS: CardSpec[] = [
  { id: "C1", title: "1,300 TONNE BRIDGE", sub: "SWAPPED IN 43 HOURS", accent: "blue", in: 0.5, out: 5.9, x: 170, y: 316, scramble: 0.5, tone: "light", hl: [{ in: "title", word: "1,300", kind: "box" }, { in: "sub", word: "43 HOURS", kind: "circle" }] },
  { id: "C2", title: "SANYUAN BRIDGE", sub: "BEIJING, 3RD RING ROAD", accent: "blue", in: 6.0, out: 8.5, x: 220, y: 316, tone: "light", hl: [{ in: "title", word: "SANYUAN", kind: "red" }] },
  { id: "C3", title: "REWIND", accent: "red", in: 8.6, out: 9.8, x: 390, y: 350, tone: "red", hl: [] },
  { id: "C4", title: "BUILT 1984", sub: "206,000 VEHICLES A DAY", accent: "blue", in: 9.9, out: 14.6, x: 240, y: 316, scramble: 1.6, tone: "light", hl: [{ in: "title", word: "1984", kind: "box" }, { in: "sub", word: "206,000", kind: "red" }] },
  { id: "C5", title: "A NORMAL REBUILD", sub: "MONTHS OF CLOSURES", accent: "red", in: 15.0, out: 17.9, x: 40, y: 320, tone: "light", hl: [{ in: "sub", word: "MONTHS", kind: "circle" }] },
  { id: "C6", title: "THE NEW DECK", sub: "BUILT BESIDE THE ROAD", accent: "blue", in: 18.9, out: 22.9, x: 270, y: 270, tone: "light", hl: [{ in: "title", word: "NEW", kind: "box" }] },
  { id: "C7", title: "FRIDAY, 11 PM", sub: "ROAD CLOSED", accent: "red", in: RC(0.8), out: RC(8.8), x: 316, y: 304, scramble: 0.4, tone: "dark", hl: [{ in: "title", word: "11 PM", kind: "box" }, { in: "sub", word: "ROAD CLOSED", kind: "red" }] },
  { id: "C8", title: "2 CARRIERS", sub: "50 M LONG EACH", accent: "blue", in: RC(10.0), out: RC(17.5), x: 330, y: 336, scramble: 0.4, tone: "dark", hl: [{ in: "title", word: "2", kind: "box" }, { in: "sub", word: "50 M", kind: "red" }] },
  { id: "C9", title: "THE OLD DECK CRACKS", accent: "red", in: BD(3.0), out: BD(11.5), x: 70, y: 330, tone: "dark", hl: [{ in: "title", word: "CRACKS", kind: "box" }] },
  { id: "C10", title: "CUT UP WHERE IT STANDS", sub: "PIECES UP TO 139 TONNES", accent: "blue", in: 42.8, out: 47.4, x: 70, y: 240, tone: "light", hl: [{ in: "sub", word: "139 TONNES", kind: "circle" }] },
  { id: "C11", title: "6 METRES A MINUTE", accent: "blue", in: 49.9, out: 51.9, x: 176, y: 316, scramble: 0.4, tone: "light", hl: [{ in: "title", word: "6 METRES", kind: "box" }] },
  { id: "C12", title: "SET DOWN", sub: "WITHIN 9 MM", accent: "blue", in: 51.9, out: 53.9, x: 350, y: 220, tone: "light", hl: [{ in: "sub", word: "9 MM", kind: "circle" }] },
  { id: "C13", title: "SUNDAY EVENING", sub: "OPEN AGAIN", accent: "blue", in: 55.8, out: 58.2, x: 244, y: 370, tone: "light", hl: [{ in: "sub", word: "OPEN AGAIN", kind: "box" }] },
  { id: "C14", title: "43 HOURS", sub: "OR MONTHS OF ROADWORKS?", accent: "blue", in: 58.8, out: 62.9, x: 316, y: 450, scramble: 0.5, tone: "dark", hl: [{ in: "title", word: "43 HOURS", kind: "box" }, { in: "sub", word: "MONTHS", kind: "circle" }] },
];
