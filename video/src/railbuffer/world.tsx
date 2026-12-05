import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { M, ballastTex, concreteTex, grassTex, hillsTex, skyTex } from "./tex";
import { Coach, Loco, ScrewCoupling } from "./parts";
import { BUF_LEN, GAUGE, T, Vehicle, camAt, compressionAt, distAt, trainLayout } from "./timeline";

const mod = (a: number, n: number) => ((a % n) + n) % n;

// ---------- environment lighting ----------
export const Env: React.FC<{ background?: boolean; envIntensity?: number }> = ({ background = true, envIntensity = 0.9 }) => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = envIntensity;
    if (background) {
      scene.background = skyTex();
      scene.fog = new THREE.Fog("#dcd9c8", 70, 420);
    }
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.05;
  }, [gl, scene, background, envIntensity]);
  return null;
};

export const Sun: React.FC<{ focus: [number, number, number]; size?: number }> = ({ focus, size = 16 }) => {
  const light = useRef<THREE.DirectionalLight>(null);
  useLayoutEffect(() => {
    const l = light.current!;
    l.target.position.set(...focus);
    l.target.updateMatrixWorld();
    l.shadow.camera.left = l.shadow.camera.bottom = -size;
    l.shadow.camera.right = l.shadow.camera.top = size;
    l.shadow.camera.updateProjectionMatrix();
  });
  return (
    <>
      <hemisphereLight args={["#cfe0f0", "#5a5240", 0.9]} />
      <directionalLight
        ref={light}
        position={[focus[0] + 18, focus[1] + 30, focus[2] + 22]}
        intensity={3.1}
        color="#fff1dc"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
      />
    </>
  );
};

// ---------- track ----------
const SLEEPER_GAP = 0.6;
const X0 = -70, X1 = 80;
const Track: React.FC<{ z: number; s: number }> = ({ z, s }) => {
  const n = Math.ceil((X1 - X0) / SLEEPER_GAP);
  const ref = useRef<THREE.InstancedMesh>(null);
  const g = useMemo(() => {
    const sleeper = new THREE.BoxGeometry(0.26, 0.2, 2.75);
    const head = new THREE.BoxGeometry(X1 - X0, 0.05, 0.072);
    const web = new THREE.BoxGeometry(X1 - X0, 0.09, 0.022);
    const foot = new THREE.BoxGeometry(X1 - X0, 0.02, 0.14);
    const clip = new THREE.BoxGeometry(0.08, 0.05, 0.05);
    return { sleeper, head, web, foot, clip };
  }, []);
  const sleeperMat = useMemo(() => new THREE.MeshStandardMaterial({ map: concreteTex(), roughness: 0.9 }), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const off = mod(s, SLEEPER_GAP);
    for (let i = 0; i < n; i++) {
      m.makeTranslation(X0 + i * SLEEPER_GAP - off, 0.0, 0);
      ref.current!.setMatrixAt(i, m);
    }
    ref.current!.instanceMatrix.needsUpdate = true;
  });
  const cx = (X0 + X1) / 2;
  const rz = GAUGE / 2 + 0.036;
  return (
    <group position={[0, 0, z]}>
      <instancedMesh ref={ref} args={[g.sleeper, sleeperMat, n]} position={[0, -0.12, 0]} castShadow receiveShadow />
      {[-rz, rz].map((rzz) => (
        <group key={rzz} position={[cx, 0, rzz]}>
          <mesh geometry={g.foot} material={M.rail} position={[0, -0.01, 0]} receiveShadow />
          <mesh geometry={g.web} material={M.rail} position={[0, 0.045, 0]} castShadow receiveShadow />
          <mesh geometry={g.head} material={M.railHead} position={[0, 0.112, 0]} castShadow receiveShadow />
        </group>
      ))}
    </group>
  );
};

const Ground: React.FC<{ s: number }> = ({ s }) => {
  const ballast = useMemo(() => {
    const t = ballastTex().clone();
    t.needsUpdate = true;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set((X1 - X0) / 2.2, 6);
    return new THREE.MeshStandardMaterial({ map: t, roughness: 1 });
  }, []);
  const grass = useMemo(() => {
    const t = grassTex().clone();
    t.needsUpdate = true;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(120, 80);
    return new THREE.MeshStandardMaterial({ map: t, roughness: 1, color: "#d8e0c0" });
  }, []);
  (ballast.map as THREE.Texture).offset.x = s / 2.2;
  (grass.map as THREE.Texture).offset.x = s / 6;
  const bed = useMemo(() => {
    // trapezoid ballast bed under two tracks
    const sh = new THREE.Shape();
    // shape x maps to world z = −x after the rotation below
    sh.moveTo(-4.0, -0.6);
    sh.lineTo(-2.2, -0.1);
    sh.lineTo(7.5, -0.1);
    sh.lineTo(9.4, -0.6);
    const g = new THREE.ExtrudeGeometry(sh, { depth: X1 - X0, bevelEnabled: false });
    g.translate(0, 0, X0);
    g.rotateY(Math.PI / 2);
    // remap uvs: use world x/z
    const pos = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) - X0) / (X1 - X0), (pos.getZ(i) + 9.4) / 13.4);
    return g;
  }, []);
  return (
    <>
      <mesh geometry={bed} material={ballast} receiveShadow />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.6, 0]} material={grass} receiveShadow>
        <planeGeometry args={[1600, 1100]} />
      </mesh>
    </>
  );
};

// ---------- overhead electrification ----------
const MAST_GAP = 48;
const Catenary: React.FC<{ s: number }> = ({ s }) => {
  const g = useMemo(
    () => ({
      mast: new THREE.BoxGeometry(0.3, 8.2, 0.3),
      arm: new THREE.CylinderGeometry(0.05, 0.05, 5.2, 8),
      wire: new THREE.CylinderGeometry(0.012, 0.012, X1 - X0 + 100, 6),
      ins: new THREE.CylinderGeometry(0.08, 0.08, 0.45, 10),
    }),
    [],
  );
  const off = mod(s, MAST_GAP);
  const masts = [];
  for (let x = -96; x <= 130; x += MAST_GAP) masts.push(x - off);
  return (
    <group>
      {masts.map((x) => (
        <group key={x} position={[x, 0, 3.3]}>
          <mesh geometry={g.mast} material={M.iron} position={[0, 3.6, 0]} castShadow />
          <mesh geometry={g.arm} material={M.iron} position={[0, 6.4, -2.4]} rotation={[Math.PI / 2, 0, 0]} castShadow />
          <mesh geometry={g.arm} material={M.iron} position={[0, 6.4, -7.7]} rotation={[Math.PI / 2, 0, 0]} />
          <mesh geometry={g.ins} material={M.alu} position={[0, 6.1, -3.3]} />
        </group>
      ))}
      {[0, -5.3].map((z) => (
        <group key={z}>
          <mesh geometry={g.wire} material={M.iron} position={[10, 5.5, z]} rotation={[0, 0, Math.PI / 2]} />
          <mesh geometry={g.wire} material={M.iron} position={[10, 6.5, z]} rotation={[0, 0, Math.PI / 2]} />
        </group>
      ))}
      {masts.map((x) => (
        <group key={"d" + x}>
          {[-0.33, 0, 0.33].map((f) => (
            <mesh key={f} position={[x + f * MAST_GAP, 6.0, 0]}>
              <cylinderGeometry args={[0.006, 0.006, 1, 4]} />
              <primitive object={M.iron} attach="material" />
            </mesh>
          ))}
        </group>
      ))}
    </group>
  );
};

const Backdrop: React.FC<{ s: number }> = ({ s }) => {
  const mat = useMemo(() => {
    const t = hillsTex().clone();
    t.needsUpdate = true;
    t.wrapS = THREE.RepeatWrapping;
    return new THREE.MeshBasicMaterial({ map: t, transparent: true, fog: false, depthWrite: false });
  }, []);
  (mat.map as THREE.Texture).offset.x = s * 0.00025;
  return (
    <>
      <mesh material={mat} position={[0, 34, -330]} renderOrder={-1}>
        <planeGeometry args={[1500, 140]} />
      </mesh>
      {/* the camera side also gets distant hills for the reverse angles */}
      <mesh material={mat} position={[0, 34, 330]} rotation={[0, Math.PI, 0]} renderOrder={-1}>
        <planeGeometry args={[1500, 140]} />
      </mesh>
    </>
  );
};

// ---------- train ----------
export type TrainState = {
  vehicles: Vehicle[];
  comps: number[]; // per joint
  s: number; // distance travelled (wheel rotation)
  sway: number[]; // per vehicle 0..3
  ghost?: number;
  bufScale?: number;
  droop?: number[]; // coupling damage per joint
  /** coach index lifted at its front end, pivoting on its rear bogie (overriding) */
  ride?: { i: number; lift: number };
};

export const TrainView: React.FC<TrainState> = ({ vehicles: v, comps: c, s, sway, ghost = 0, bufScale = 1, droop = [0, 0, 0], ride }) => {
  const angle = s / 0.457;
  const coachNums = ["", "IR 24117", "IR 24118", "IR 24119"];
  const joints: [number, number][] = [];
  for (let j = 0; j < 3; j++) {
    const front = v[j], rear = v[j + 1];
    joints.push([front.x - front.len / 2 + 0.25, rear.x + rear.len / 2 - 0.25]);
  }
  const coach = (i: number) => (
    <Coach
      key={i}
      x={v[i].x}
      L={v[i].len}
      num={coachNums[i]}
      angle={angle + i}
      compFront={c[i - 1]}
      compRear={c[i] ?? 0.012}
      ghost={i === 1 || i === 2 ? ghost : 0}
      sway={sway[i] ?? 0}
      bufScale={bufScale}
    />
  );
  return (
    <group>
      <Loco x={v[0].x} L={v[0].len} angle={angle} comp={c[0]} bufScale={bufScale} />
      {[1, 2, 3].map((i) => {
        if (!ride || ride.i !== i || ride.lift <= 0) return coach(i);
        const pivot = v[i].x - v[i].len / 2 + 3.6;
        const pitch = Math.atan2(ride.lift, v[i].len - 3.6);
        return (
          <group key={i} position={[pivot, 0, 0]} rotation={[0, 0, pitch]}>
            <group position={[-pivot, 0, 0]}>{coach(i)}</group>
          </group>
        );
      })}
      {joints.map(([a, b], i) => (
        <ScrewCoupling key={i} x0={b} x1={a} droop={droop[i]} />
      ))}
    </group>
  );
};

const Train: React.FC<{ f: number; ghost: number }> = ({ f, ghost }) => {
  const s = distAt(f);
  // body sway: small running roll + the jolt
  const jolt = (k: number) => {
    const fe = f - 632 - k * 4;
    return fe > 0 ? 0.006 * Math.exp(-fe / 14) * Math.sin(fe / 3) : 0;
  };
  const run = (k: number) => 0.0015 * Math.sin(f * 0.35 + k * 2) * Math.min(1, distAt(f + 1) - s > 0.2 ? 1 : 0.3);
  return (
    <TrainView
      vehicles={trainLayout(f)}
      comps={[0, 1, 2].map((j) => compressionAt(f, j))}
      s={s}
      sway={[0, 1, 2, 3].map((k) => jolt(k) + run(k))}
      ghost={ghost}
    />
  );
};

/** everything that is not the train: sky, hills, ground, two tracks, catenary */
export const Scenery: React.FC<{ s: number }> = ({ s }) => (
  <>
    <Backdrop s={s} />
    <Ground s={s} />
    <Track z={0} s={s} />
    <Track z={-5.3} s={s} />
    <Catenary s={s} />
  </>
);

// ---------- camera ----------
export const CameraRig: React.FC<{ pos: number[]; tgt: number[]; fov: number }> = ({ pos, tgt, fov }) => {
  const { camera } = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(pos[0], pos[1], pos[2]);
  cam.fov = fov;
  cam.near = 0.05;
  cam.far = 1500;
  cam.lookAt(tgt[0], tgt[1], tgt[2]);
  cam.updateProjectionMatrix();
  return null;
};

/** X-ray highlight strength for scene B (pulses twice) */
export const ghostAt = (f: number) => {
  if (f < T.aEnd - 6 || f > T.bEnd + 6) return 0;
  const t = (f - (T.aEnd - 6)) / (T.bEnd - T.aEnd + 12);
  const env = Math.min(1, t * 6, (1 - t) * 6);
  return env * (0.65 + 0.35 * Math.cos(t * Math.PI * 6));
};

export const RailWorld: React.FC<{ f: number }> = ({ f }) => {
  const s = distAt(f);
  const cam = camAt(f);
  return (
    <>
      <Env />
      <CameraRig {...cam} />
      <Sun focus={[cam.tgt[0], 0, 0]} size={f > 470 && f < 700 ? 22 : 12} />
      <Scenery s={s} />
      <Train f={f} ghost={ghostAt(f)} />
    </>
  );
};

export { BUF_LEN };
