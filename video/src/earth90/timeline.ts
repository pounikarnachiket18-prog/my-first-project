// "Agar Earth ruk jaaye?" — 90 s Indian-context reel (30 fps, 2700 frames). Every cut sits on a narration word
// (src/earth90/data/captions.json). Plates: public/earth/renders_full/<id>/NNNN.jpg, rendered natively at 1080x1920.
export const FPS = 30;
export const TOTAL = 2700;

export type Shot = { id: string; from: number; to: number; frames: number; offset?: number; filter?: string; tag?: string };

export const SHOTS: Shot[] = [
  { id: "A1", from: 0, to: 150, frames: 154 },                                   // Earth, India in view; spin freezes on "band"
  { id: "DL1", from: 150, to: 282, frames: 136, tag: "NEW DELHI · KARTAVYA PATH" }, // drone push to India Gate
  { id: "DL2", from: 282, to: 360, frames: 82, tag: "SANSAD BHAVAN" },           // Parliament House orbit
  { id: "DL3", from: 360, to: 504, frames: 130, tag: "INDIA GATE" },             // jogger, India Gate ahead
  { id: "B2", from: 504, to: 594, frames: 109, offset: 6 },                      // equator lights up, 1,670 km/h
  { id: "C1", from: 594, to: 627, frames: 44, tag: "MUMBAI" },                   // ordinary morning traffic
  { id: "C2", from: 627, to: 739, frames: 114 },                                 // the stop: hero flung east (slow motion)
  { id: "C3", from: 739, to: 832, frames: 94 },                                  // everything streams east
  { id: "DL4", from: 832, to: 927, frames: 106, tag: "NEW DELHI" },              // vehicles flung past India Gate
  { id: "DL5", from: 927, to: 1065, frames: 139 },                               // dust wall swallows Sansad Bhavan
  { id: "D1", from: 1065, to: 1131, frames: 72 },                                // superfast winds
  { id: "D2", from: 1131, to: 1187, frames: 60, tag: "MARINE DRIVE" },          // Arabian Sea rears up
  { id: "D3", from: 1187, to: 1229, frames: 48 },                                // the wave towers over the promenade
  { id: "D4", from: 1229, to: 1305, frames: 78 },                                // wrecked street
  { id: "E1", from: 1305, to: 1398, frames: 94 },                                // survivor sits up
  { id: "E2", from: 1398, to: 1578, frames: 184 },                               // orbit diagram: 1 din = 1 saal
  { id: "F1", from: 1578, to: 1683, frames: 109 },                               // half day / half night
  { id: "F2", from: 1683, to: 1743, frames: 64, tag: "THAR", filter: "contrast(1.3) saturate(1.7) sepia(0.35) brightness(0.92) hue-rotate(-10deg)" },
  { id: "F3", from: 1743, to: 1791, frames: 52, tag: "LADAKH", filter: "contrast(1.15) saturate(1.2) brightness(0.98)" },
  { id: "DL6", from: 1791, to: 1887, frames: 115, tag: "NEW DELHI · 6 MAHINE DIN" },  // scorched under a sun that never sets
  { id: "DL7", from: 1887, to: 2058, frames: 176, tag: "NEW DELHI · 6 MAHINE RAAT" }, // India Gate under snow
  { id: "G1", from: 2058, to: 2135, frames: 81, filter: "contrast(1.1) saturate(1.3) sepia(0.15)" }, // sunrise, Marine Drive
  { id: "G2", from: 2135, to: 2238, frames: 104 },                               // Earth spinning again
  { id: "DL8", from: 2238, to: 2520, frames: 286, tag: "INDIA GATE · SUNRISE" }, // sunrise behind India Gate, crane up
];

export const BEATS = {
  freeze: 81,       // "band" 2.70 s
  title: 108,
  delhiSpeed: 476,  // "1,470" 15.88 s
  eqSpeed: 529,     // "1,670" 17.63 s
  groundStop: 627,  // "ruk gayi" 20.9 s
  delhiStorm: 832,
  wall: 927,        // "dhool" 30.9 s
  waveHit: 1229,    // "destruction" 40.99 s
  strike: 1433,     // "...ka nahi" 47.76 s
  oneYear: 1460,    // "ek saal" 48.67 s
  sixDay: 1606,     // "6 mahine ... din" 53.5 s
  sixNight: 1670,   // "6 mahine ... raat" 55.65 s
  endCard: 2520,    // 84.0 s
  finalHit: 2655,   // 88.5 s
  black: 2685,
};
