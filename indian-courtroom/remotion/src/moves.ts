// Planned camera moves. In the animatic they are approximated on the still panel; in the film they are real 3D camera moves.
type M = {z: [number, number]; x?: [number, number]; y?: [number, number]; note: string; bubble?: number};
export const MOVES: Record<string, M> = {
  S01: {z: [1, 1.16], note: '30 mm, slow push-in'}, S02: {z: [1.04, 1.12], note: '36 mm, finger lands on mute'}, S03: {z: [1.02, 1.08], note: '84 mm, hold'},
  S04: {z: [1.02, 1.08], x: [1, -1], note: '27 mm, slide with the note'}, S05: {z: [1, 1.22], note: 'macro, push to the note'}, S06: {z: [1.08, 1.02], x: [1.5, -1], note: '42 mm, track left to right'},
  S07: {z: [1, 1.05], note: '50 mm, creep in', bubble: 8}, S08: {z: [1.03, 1.12], x: [-1, 2], note: '36 mm OTS, rack to husband'}, S09: {z: [1, 1.07], note: '80 mm, push-in'},
  S10: {z: [1, 1.06], note: '38 mm, monitor'}, S11: {z: [1, 1.05], note: '60 mm, husband POV'}, S12: {z: [1.02, 1.09], note: '72 mm, slow push'}, S13: {z: [1.02, 1.1], x: [1, -1], note: '64 mm, quarter orbit'},
  S14: {z: [1, 1.08], note: '56 mm, handheld breath'}, S15: {z: [1.04, 1], note: '54 mm low angle'}, S16: {z: [1, 1.08], y: [0, 1], note: '40 mm, tilt with the file'}, S17: {z: [1.06, 1], note: '30 mm over the pages'},
  S18: {z: [1, 1.14], note: '32 mm webcam, he leans in'}, S19: {z: [1.02, 1.07], note: '48 mm, profile'}, S20: {z: [1.02, 1.05], note: '27 mm, three knocks'}, S21: {z: [1, 1.12], note: '36 mm, both turn together'},
  S22: {z: [1.02, 1.12], note: '34 mm, door bursts open'}, S23: {z: [1.1, 1], x: [2, 0], note: '25 mm, reveal: one room'}, S24: {z: [1, 1.12], note: '50 mm, tilt down to the pistol'}, S25: {z: [1, 1.07], note: '42 mm, push-in'},
  S26: {z: [1, 1.06], note: '84 mm, slow push'}, S27: {z: [1.12, 1], note: '40 mm, pull back, then settle', bubble: 14},
};
