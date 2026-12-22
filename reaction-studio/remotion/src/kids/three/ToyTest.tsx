import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { interpolate, Easing, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { useThree } from "@react-three/fiber";
import { Post } from "./Post";
import { BlupMesh, ContactShadow } from "./BlupMesh";
import { HORIZON_COLOR, Sky, ToyWorld } from "./ToyWorld";
import { Puppy } from "./Puppy";

// Proba 3D: Blup în lumea de jucărie, cu lumină caldă de după-amiază, adâncime de câmp și o mișcare lentă de cameră.

const Rig: React.FC<{ pos: [number, number, number]; at: [number, number, number] }> = ({ pos, at }) => {
  const { camera } = useThree();
  camera.position.set(...pos);
  camera.lookAt(...at);
  camera.updateProjectionMatrix();
  return null;
};

const Env: React.FC = () => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.5;
  }, [gl, scene]);
  return null;
};

export const ToyTest: React.FC<{ fx?: boolean; pup?: boolean }> = ({ fx = true, pup = false }) => {
  const f = useCurrentFrame();
  const { width, height, fps, durationInFrames } = useVideoConfig();
  const t = f / fps;
  const u = interpolate(f, [0, durationInFrames - 1], [0, 1], { easing: Easing.inOut(Easing.sin) });
  const cam: [number, number, number] = [1.1 - 1.5 * u, 1.7 + 0.15 * u, 9.6 - 1.6 * u];
  // un salt mic la mijloc, apoi face cu mâna
  const hop = interpolate(f, [40, 62], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const wave = interpolate(f, [70, 80, 120, 130], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows
      camera={{ position: cam, fov: 34, near: 0.1, far: 200 }}
      gl={{ antialias: true, toneMapping: fx ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping }}
    >
      <Sky />
      <fog attach="fog" args={[HORIZON_COLOR, 16, 60]} />
      <Env />
      <Rig pos={cam} at={[0, 0.95, -0.4]} />
      <hemisphereLight args={["#CFE4FF", "#4E7F34", 0.3]} />
      {/* soarele: cald, jos, din stânga-față; umbre moi */}
      <directionalLight
        position={[-6, 4.2, 4]}
        intensity={4.0}
        color="#FFC98A"
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-9}
        shadow-camera-right={9}
        shadow-camera-top={9}
        shadow-camera-bottom={-9}
        shadow-camera-far={40}
        shadow-radius={5}
        shadow-bias={-0.0004}
      />
      {/* lumina din spate (contur roz-cald) și o umplere rece, slabă */}
      <directionalLight position={[4, 3, -6]} intensity={2.2} color="#FFB0C8" />
      <directionalLight position={[5, 1.5, 6]} intensity={0.35} color="#CFE6FF" />
      <ToyWorld t={t} bushes={[{ x: 2.2, z: -1.6, s: 1.15 }]} />
      {pup ? (
        <group position={[1.25, 0, -0.9]} rotation={[0, -0.55, 0]} scale={0.95}>
          <ContactShadow r={0.8} />
          <Puppy t={t} look={[-0.35, 0.05]} bark={Math.max(0, Math.sin(t * 5)) * 0.6} tilt={0.12 * Math.sin(t * 1.3)} />
        </group>
      ) : null}
      <ContactShadow x={pup ? -0.5 : 0} r={1.3} k={1 - 0.6 * Math.sin(hop * Math.PI)} />
      <group position={[pup ? -0.5 : 0, 0, 0]} rotation={[0, (pup ? 0.25 : -0.18) + 0.06 * Math.sin(t * 0.9), 0]}>
        <BlupMesh t={t} face={wave > 0.2 ? "happy" : hop > 0 && hop < 1 ? "wow" : "smile"} hop={hop} wave={wave} look={[0.04, -0.02]} />
      </group>
      {fx ? <Post width={width} height={height} focus={[0, 0.95, 0]} range={2.4} bokeh={4.5} grain={0.1} vignette={0.38} /> : null}
    </ThreeCanvas>
  );
};
