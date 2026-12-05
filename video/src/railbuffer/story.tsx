// STORY EXTENSION (38.5 s → 1:20): "What if the coaches met without buffers?"
// Told visually, following the reference's logic (buffers absorb the shock):
//   X1 1155–1275  back at the gap: buffers flash red and are removed
//   X2 1275–1385  wide: the train brakes, coaches slam together, sparks
//   X3 1385–1565  slow-motion replay at the gap: bare steel hits steel
//   X4 1565–1685  wide 3/4: coach B rides up over coach A (overriding) → freeze
//   X5 1685–1745  rewind; the buffers come back
//   X6 1745–2055  split screen: same brake, WITHOUT vs WITH buffers
//   X7 2055–2400  train sets off safely, camera rises, end card
import React, { useMemo } from "react";
import * as THREE from "three";
import { BUF_H, BUF_LEN, BUF_Z, Key, camFromKeys, distAt, easeInOut, layoutFromGaps, shake, smooth } from "./timeline";
import { Env, Sun, CameraRig, CloseFill, Scenery, TrainView, TrainState } from "./world";
import { rng } from "./tex";

export const X = { x1: 1155, x2: 1275, x3: 1385, x4: 1565, x5: 1685, x6: 1745, x7: 2055, end: 2400 };

// ---------------- crash model (event clock E, in frames) ----------------
const E0 = 50; // brake application
const V0 = 0.4; // m per frame (12 m/s)
const STOP = 75; // frames to stop
const IMPACT = (j: number) => E0 + 10 + 5 * j;

const travelled = (E: number) => {
  if (E < E0) return V0 * E;
  const x = Math.min(E - E0, STOP);
  return V0 * E0 + V0 * (x - (x * x) / (2 * STOP));
};

export type Crash = TrainState & { impacts: { j: number; at: number }[]; shake: number };

export const crashModel = (E: number, buffers: boolean): Crash => {
  const gaps: number[] = [];
  const comps: number[] = [];
  const sway = [0, 0, 0, 0];
  const droop = [0, 0, 0];
  let ride: TrainState["ride"];
  let shk = 0;
  for (let j = 0; j < 3; j++) {
    if (buffers) {
      // same damped jolt as reference scene E: buffers take ~100 mm and rebound
      const fe = E - E0 - 2 - 5 * j;
      const c = 0.012 + (fe > 0 ? 0.105 * Math.exp(-fe / 16) * Math.max(0, Math.cos(fe / 7.5)) * smooth(fe / 4) : 0);
      comps.push(c);
      gaps.push(2 * (BUF_LEN - c));
      if (fe > 0) {
        sway[j + 1] += 0.005 * Math.exp(-fe / 14) * Math.sin(fe / 3);
        shk = Math.max(shk, 0.03 * Math.exp(-fe / 10));
      }
    } else {
      // nothing between the headstocks: the gap closes until steel hits steel
      const x = E - (IMPACT(j) - 10);
      let closure = 0;
      if (x > 0 && x < 10) closure = 1.22 * (x / 10) ** 2;
      else if (x >= 10) closure = 1.22 - 0.16 * Math.exp(-(x - 10) / 7) * Math.abs(Math.sin((x - 10) / 3));
      if (j === 1 && x > 17) {
        // coach B climbs onto coach A
        const k = smooth((x - 17) / 50);
        ride = { i: 2, lift: 0.95 * k };
        closure += 0.7 * k;
      }
      comps.push(0.012);
      gaps.push(2 * BUF_LEN - closure);
      if (x >= 10) {
        const t = x - 10;
        sway[j + 1] += 0.014 * Math.exp(-t / 10) * Math.sin(t / 2.2);
        droop[j] = smooth(t / 6);
        shk = Math.max(shk, 0.16 * Math.exp(-t / 9));
      }
    }
  }
  return {
    vehicles: layoutFromGaps(gaps),
    comps,
    s: distAt(X.x1) + travelled(E),
    sway,
    droop,
    ride,
    impacts: buffers ? [] : [0, 1, 2].map((j) => ({ j, at: IMPACT(j) })),
    shake: shk,
  };
};

// ---------------- sparks ----------------
const SPARK_N = 46;
const sparkGeo = new THREE.BoxGeometry(1, 1, 1);
const sparkMat = new THREE.MeshBasicMaterial({ color: "#ffb347", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
const sparkHot = new THREE.MeshBasicMaterial({ color: "#fff1c4", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });

const SparkBurst: React.FC<{ origin: [number, number, number]; t: number; seed: number }> = ({ origin, t, seed }) => {
  const parts = useMemo(() => {
    const R = rng(seed);
    return Array.from({ length: SPARK_N }, () => {
      const side = Math.sign(origin[2]) || (R() < 0.5 ? -1 : 1);
      return {
        v: [(R() - 0.5) * 3.5, 0.8 + R() * 3.4, side * (0.6 + R() * 3.2)] as const,
        life: 9 + R() * 18,
        size: 0.012 + R() * 0.018,
        hot: R() < 0.3,
      };
    });
  }, [seed, origin]);
  if (t < 0 || t > 30) return null;
  const sec = t / 30;
  return (
    <group position={origin}>
      {parts.map((p, i) => {
        if (t > p.life) return null;
        const x = p.v[0] * sec, y = p.v[1] * sec - 4.9 * sec * sec, z = p.v[2] * sec;
        const vy = p.v[1] - 9.8 * sec;
        const vel = new THREE.Vector3(p.v[0], vy, p.v[2]);
        const len = 0.05 + vel.length() * 0.025;
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), vel.normalize());
        const fade = 1 - t / p.life;
        return <mesh key={i} geometry={sparkGeo} material={p.hot ? sparkHot : sparkMat} position={[x, y, z]} quaternion={q} scale={[p.size * fade, p.size * fade, len]} />;
      })}
      <pointLight color="#ffb050" intensity={60 * Math.exp(-t / 4)} distance={6} decay={2} />
    </group>
  );
};

const Sparks: React.FC<{ crash: Crash; E: number }> = ({ crash, E }) => (
  <>
    {crash.impacts.map(({ j, at }) => {
      const front = crash.vehicles[j], rear = crash.vehicles[j + 1];
      const x = (front.x - front.len / 2 + rear.x + rear.len / 2) / 2;
      return [-BUF_Z, BUF_Z, 0].map((z, k) => <SparkBurst key={`${j}-${k}`} origin={[x, BUF_H + (k === 2 ? -0.05 : 0), z]} t={E - at} seed={j * 31 + k * 7 + 3} />);
    })}
  </>
);

// ---------------- scene component ----------------
export const StoryWorld: React.FC<{ E: number; buffers: boolean; cam: { pos: number[]; tgt: number[]; fov: number }; bufScale?: number; ghost?: number; sOverride?: number }> = ({
  E,
  buffers,
  cam,
  bufScale,
  ghost = 0,
  sOverride,
}) => {
  const crash = crashModel(E, buffers);
  const s = sOverride ?? crash.s;
  return (
    <>
      <Env />
      <CameraRig {...cam} />
      <CloseFill cam={cam} />
      <Sun focus={[cam.tgt[0], 0, 0]} size={16} />
      <Scenery s={s} />
      <TrainView {...crash} s={s} bufScale={bufScale ?? (buffers ? 1 : 0)} ghost={ghost} />
      {!buffers && <Sparks crash={crash} E={E} />}
    </>
  );
};

// ---------------- per-beat clocks + cameras (absolute frame F) ----------------
type V3 = [number, number, number];
const k = (f: number, pos: V3, tgt: V3, fov: number, ease?: Key["ease"]): Key => ({ f, pos, tgt, fov, ease });

const camKeysX: Key[] = [
  // X1 — the reference's buffer framing (scene A)
  k(X.x1, [-0.15, 2.35, 3.9], [0, 0.95, 0.1], 52),
  k(X.x2 - 1, [0.05, 2.15, 3.45], [0, 1.0, 0.2], 50, "io"),
  // X2 — the reference's wide side view (scene D)
  k(X.x2, [3.5, 3.8, 26], [0.5, 2.3, 0], 45),
  k(X.x3 - 1, [-1.2, 3.5, 24], [-0.5, 2.2, 0], 44, "lin"),
  // X3 — the reference's camera-in-the-gap (scene F), slow push
  k(X.x3, [2.6, 0.75, 4.4], [0, 1.15, 0.85], 56),
  k(X.x4 - 1, [1.9, 0.85, 3.7], [0, 1.2, 0.8], 52, "io"),
  // X4 — low 3/4 wide on the overriding coach
  k(X.x4, [7.5, 1.0, 10.5], [-1.5, 2.0, 0], 46),
  k(X.x5 - 1, [6.2, 1.25, 9.2], [-1.5, 2.2, 0], 44, "io"),
];

/** event clock + camera for the full-frame beats X1–X5 */
export const storyFrame = (F: number) => {
  let E = 0;
  let buffers = false;
  let bufScale: number | undefined;
  let ghost = 0;
  let camF = F;
  if (F < X.x2) {
    // X1: crawling train, buffers glow then vanish
    const lf = F - X.x1;
    E = -40 + lf * 0.08; // nearly stopped (s barely moves)
    buffers = true;
    ghost = lf < 70 ? Math.min(1, lf / 10) * (0.7 + 0.3 * Math.cos(lf * 0.35)) : Math.max(0, 1 - (lf - 70) / 10);
    bufScale = 1 - easeInOut((lf - 55) / 22);
  } else if (F < X.x3) {
    E = F - X.x2; // real time, 0 → 110
  } else if (F < X.x4) {
    E = 52 + ((F - X.x3) / (X.x4 - X.x3)) * 38; // slow motion ×0.21 around the hero impact (65)
  } else if (F < X.x5) {
    const lf = F - X.x4;
    E = 90 + Math.min(lf, 100) * 1.0; // overriding builds; last 20 f freeze
  } else {
    // X5 rewind: run the clock backwards to before the brake, buffers return
    const lf = F - X.x5;
    const t = easeInOut(lf / (X.x6 - X.x5));
    E = 190 - 190 * t;
    camF = X.x5 - 1;
    bufScale = smooth((lf - 40) / 16);
  }
  const crash = crashModel(Math.max(E, -40), false);
  let cam = camFromKeys(camKeysX, camF);
  cam = shake(cam, F, (F >= X.x5 ? 0 : crash.shake) + 0.006);
  return { E: Math.max(E, -40), buffers, bufScale, ghost, cam };
};

/** split screen (X6): both halves share the clock and the camera */
export const splitFrame = (F: number) => {
  const lf = F - X.x6;
  const E = lf - 25;
  const cam = camFromKeys(
    [k(0, [1.2, 2.5, 10.5], [0, 1.7, 0], 40), k(X.x7 - X.x6, [0.2, 2.2, 8.6], [0, 1.6, 0], 40, "io")],
    lf,
  );
  return { E, cam };
};

/** outro (X7): train departs, camera rises and lets it go */
export const outroFrame = (F: number) => {
  const lf = F - X.x7;
  const dur = X.end - X.x7;
  // accelerate from rest to ~8 m/s over 200 frames
  const VMAX = 8 / 30, TA = 200;
  const travel = (u: number) => (u < TA ? (0.5 * VMAX * u * u) / TA : 0.5 * VMAX * TA + VMAX * (u - TA));
  const sTravel = travel(lf);
  const cam = camFromKeys(
    [
      k(0, [0.3, 1.55, 2.7], [0, 1.1, 0.5], 48),
      k(100, [0.8, 2.0, 4.2], [0, 1.25, 0.3], 48, "io"),
      k(220, [5, 7.5, 24], [-4, 2.2, 0], 45, "io"),
      k(dur, [8, 12, 34], [-2, 2.4, 0], 44, "lin"),
    ],
    lf,
  );
  // the camera rides with the train for ~3.5 s, then stays put and lets it go
  const back = sTravel - travel(Math.min(lf, 105));
  const pos: V3 = [cam.pos[0] - back, cam.pos[1], cam.pos[2]];
  const tgt: V3 = [cam.tgt[0], cam.tgt[1], cam.tgt[2]];
  return { cam: shake({ pos, tgt, fov: cam.fov }, F, 0.006), s: distAt(X.x1) + 30 + sTravel, ending: smooth((lf - (dur - 115)) / 20) };
};
