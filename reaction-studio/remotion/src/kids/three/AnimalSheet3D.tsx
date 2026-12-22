import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { useThree } from "@react-three/fiber";
import { ANIMALS_3D } from "./Animals3D";
import { BlupMesh, ContactShadow } from "./BlupMesh";
import { Post } from "./Post";

// Planșa de personaje 3D (pentru verificare): Blup și prietenii, în lumină de studio caldă.

const Env: React.FC = () => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.5;
    scene.background = new THREE.Color("#F3DCC4");
  }, [gl, scene]);
  return null;
};

const Rig: React.FC<{ pos: [number, number, number]; at: [number, number, number] }> = ({ pos, at }) => {
  const { camera } = useThree();
  camera.position.set(...pos);
  camera.lookAt(...at);
  return null;
};

export const AnimalSheet3D: React.FC<{ slugs?: string[]; open?: number }> = ({ slugs = ["dog", "chicken", "pig", "cow"], open = 0 }) => {
  const f = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = f / fps;
  const n = slugs.length + 1;
  const gap = 2.25;
  return (
    <ThreeCanvas width={width} height={height} shadows camera={{ position: [0, 1.6, 12], fov: 30 }} gl={{ antialias: true, toneMapping: THREE.NoToneMapping }}>
      <Env />
      <Rig pos={[0, 1.7, 12.5]} at={[0, 0.85, 0]} />
      <hemisphereLight args={["#FFF1E0", "#B98A6A", 0.45]} />
      <directionalLight position={[-5, 6, 6]} intensity={3.4} color="#FFDDB0" castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={6} shadow-camera-bottom={-6} shadow-radius={6} shadow-bias={-0.0004} />
      <directionalLight position={[4, 3, -5]} intensity={1.8} color="#FFB9D0" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[60, 60]} />
        <meshStandardMaterial color="#EFD2B4" roughness={0.95} />
      </mesh>
      {["blup", ...slugs].map((s, i) => {
        const x = (i - (n - 1) / 2) * gap;
        const A = ANIMALS_3D[s];
        return (
          <group key={s} position={[x, 0, 0]} rotation={[0, -x * 0.04, 0]}>
            <ContactShadow r={s === "blup" ? 1.2 : 0.85} />
            {s === "blup" ? <BlupMesh t={t} face="happy" look={[0, 0]} /> : A ? <A t={t} open={open} /> : null}
          </group>
        );
      })}
      <Post width={width} height={height} focus={[0, 0.9, 0]} range={8} bokeh={1} grain={0.06} vignette={0.3} />
    </ThreeCanvas>
  );
};
