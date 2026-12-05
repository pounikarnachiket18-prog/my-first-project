import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { M, ballastTex, concreteTex, grassTex, hillsTex, skyTex } from "./tex";
import { Coach, Loco, ScrewCoupling } from "./parts";
import { BUF_LEN, GAUGE, T, Vehicle, camAt, compressionAt, distAt, trainLayout } from "./timeline";

const mod = (a: number, n: number) => ((a % n) + n) % n;

// ---------- environment lighting ----------
/** direction the sun comes from (late afternoon, raking across the coach sides) */
export const SUN_DIR = new THREE.Vector3(24, 15, 21).normalize();

/** outdoor reflection probe: sky gradient dome, warm sun disc, dark ground */
const outdoorEnvScene = () => {
  const sc = new THREE.Scene();
  const c = document.createElement("canvas");
  c.width = 8;
  c.height = 256;
  const g = c.getContext("2d")!;
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, "#5d7fa0");
  gr.addColorStop(0.42, "#a9bccb");
  gr.addColorStop(0.5, "#f0dcb8"); // horizon
  gr.addColorStop(0.53, "#6d6650"); // fields
  gr.addColorStop(1, "#2e2a22");
  g.fillStyle = gr;
  g.fillRect(0, 0, 8, 256);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  const dome = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide }));
  sc.add(dome);
  const sun = new THREE.Mesh(new THREE.SphereGeometry(3.2, 16, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.86, 0.62).multiplyScalar(14) }));
  sun.position.copy(SUN_DIR).multiplyScalar(44);
  sc.add(sun);
  return sc;
};

export const Env: React.FC<{ background?: boolean; envIntensity?: number; studio?: boolean; exposure?: number }> = ({ background = true, envIntensity = 0.9, studio = false, exposure = 1.0 }) => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = (studio ? pm.fromScene(new RoomEnvironment(), 0.04) : pm.fromScene(outdoorEnvScene(), 0.0)).texture;
    scene.environmentIntensity = envIntensity;
    if (background) {
      scene.background = skyTex();
      scene.fog = new THREE.Fog("#d8ccb4", 55, 380);
    }
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = exposure;
  }, [gl, scene, background, envIntensity, studio, exposure]);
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
      <hemisphereLight args={["#b9cde0", "#5c5038", 0.55]} />
      <directionalLight
        ref={light}
        position={[focus[0] + SUN_DIR.x * 36, focus[1] + SUN_DIR.y * 36, focus[2] + SUN_DIR.z * 36]}
        intensity={3.6}
        color="#ffdcae"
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
    const clip = new THREE.TorusGeometry(0.035, 0.011, 6, 12, Math.PI * 1.2);
    const plate = new THREE.BoxGeometry(0.2, 0.014, 0.34);
    return { sleeper, head, web, foot, clip, plate };
  }, []);
  const plates = useRef<THREE.InstancedMesh>(null);
  const clips = useRef<THREE.InstancedMesh>(null);
  const rz = GAUGE / 2 + 0.036;
  const sleeperMat = useMemo(() => new THREE.MeshStandardMaterial({ map: concreteTex(), roughness: 0.9 }), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const off = mod(s, SLEEPER_GAP);
    for (let i = 0; i < n; i++) {
      m.makeTranslation(X0 + i * SLEEPER_GAP - off, 0.0, 0);
      ref.current!.setMatrixAt(i, m);
    }
    ref.current!.instanceMatrix.needsUpdate = true;
    // rail seats: a plate under each rail on every sleeper, two elastic clips per seat
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, Math.PI / 2));
    const one = new THREE.Vector3(1, 1, 1);
    let k = 0, kc = 0;
    for (let i = 0; i < n; i++) {
      const x = X0 + i * SLEEPER_GAP - off;
      for (const rzz of [-rz, rz]) {
        m.makeTranslation(x, -0.012, rzz);
        plates.current!.setMatrixAt(k++, m);
        for (const side of [-1, 1]) {
          m.compose(new THREE.Vector3(x, 0.012, rzz + side * 0.075), q, one);
          clips.current!.setMatrixAt(kc++, m);
        }
      }
    }
    plates.current!.instanceMatrix.needsUpdate = true;
    clips.current!.instanceMatrix.needsUpdate = true;
  });
  const cx = (X0 + X1) / 2;
  return (
    <group position={[0, 0, z]}>
      <instancedMesh ref={ref} args={[g.sleeper, sleeperMat, n]} position={[0, -0.12, 0]} castShadow receiveShadow />
      <instancedMesh ref={plates} args={[g.plate, M.ironDark, n * 2]} receiveShadow />
      <instancedMesh ref={clips} args={[g.clip, M.iron, n * 4]} castShadow />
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

/** soft bounce fill that travels with the camera on close shots (lifts the shadowed gap) */
export const CloseFill: React.FC<{ cam: { pos: number[]; tgt: number[] } }> = ({ cam }) => {
  const d = Math.hypot(cam.pos[0] - cam.tgt[0], cam.pos[1] - cam.tgt[1], cam.pos[2] - cam.tgt[2]);
  const k = Math.max(0, Math.min(1, (6 - d) / 3));
  if (k <= 0) return null;
  return <pointLight position={[cam.pos[0] + 0.6, cam.pos[1] + 0.9, cam.pos[2]]} intensity={5.5 * k} distance={9} decay={1.6} color="#ffe6c8" />;
};

export const RailWorld: React.FC<{ f: number; cam?: ReturnType<typeof camAt> }> = ({ f, cam: camOverride }) => {
  const s = distAt(f);
  const cam = camOverride ?? camAt(f);
  return (
    <>
      <Env />
      <CameraRig {...cam} />
      <CloseFill cam={cam} />
      <Sun focus={[cam.tgt[0], 0, 0]} size={f > 470 && f < 700 ? 22 : 12} />
      <Scenery s={s} />
      <Train f={f} ghost={ghostAt(f)} />
    </>
  );
};

export { BUF_LEN };
