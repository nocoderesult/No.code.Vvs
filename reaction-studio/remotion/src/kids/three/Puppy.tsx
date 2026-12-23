import React from "react";

// Un cățeluș-jucărie (ca o figurină de vinil): cap mare, bot crem, nas lucios, urechi moi, corp mic și rotund,
// zgardă roșie, coada care dă din ea. Doar forme simple; proporții de pui (cap mare, picioare scurte).

const TAN = "#D9A066";
const TAN_D = "#B77A45";
const CREAM = "#FBEBD3";
const BROWN = "#6B3F22";

const toy = (color: string, rough = 0.48) => <meshPhysicalMaterial color={color} roughness={rough} clearcoat={0.35} clearcoatRoughness={0.35} sheen={0.6} sheenColor="#FFF1DC" sheenRoughness={0.6} />;

const PupEye: React.FC<{ x: number; look: [number, number]; blink: number }> = ({ x, look, blink }) => {
  const R = 0.12;
  return (
    <group position={[x, 0.08, 0.47]} rotation={[0, x * 1.2, 0]} scale={[1, Math.max(0.06, 1 - blink), 1]}>
      <mesh>
        <sphereGeometry args={[R, 32, 24]} />
        <meshPhysicalMaterial color="#FFFFFF" roughness={0.1} clearcoat={1} />
      </mesh>
      <group rotation={[-look[1] * 0.6, look[0] * 0.6, 0]}>
        <mesh rotation={[Math.PI / 2, 0, 0]}>
          <sphereGeometry args={[R * 1.015, 32, 12, 0, Math.PI * 2, 0, 0.78]} />
          <meshPhysicalMaterial color="#26120A" roughness={0.05} clearcoat={1} />
        </mesh>
      </group>
      <mesh position={[0.035, 0.045, R * 0.92]}>
        <sphereGeometry args={[0.028, 12, 10]} />
        <meshBasicMaterial color="#FFFFFF" />
      </mesh>
      <mesh position={[-0.028, -0.035, R * 0.95]}>
        <sphereGeometry args={[0.012, 10, 8]} />
        <meshBasicMaterial color="#FFFFFF" />
      </mesh>
    </group>
  );
};

export const Puppy: React.FC<{ t: number; look?: [number, number]; bark?: number; tilt?: number }> = ({ t, look = [0, 0], bark = 0, tilt = 0 }) => {
  const blink = (() => {
    const c = (t + 1.9) % 3.9;
    return c > 3.7 ? Math.sin(((c - 3.7) / 0.2) * Math.PI) : 0;
  })();
  const wag = Math.sin(t * 14) * 0.5;
  const ear = 0.08 * Math.sin(t * 3.1) + 0.25 * bark;
  return (
    <group>
      {/* corpul */}
      <mesh position={[0, 0.5, -0.12]} scale={[1, 0.95, 1.12]} castShadow receiveShadow>
        <sphereGeometry args={[0.42, 40, 30]} />
        {toy(TAN)}
      </mesh>
      <mesh position={[0, 0.48, 0.13]} scale={[0.85, 0.85, 0.6]}>
        <sphereGeometry args={[0.32, 32, 24]} />
        {toy(CREAM)}
      </mesh>
      {/* picioarele */}
      {[
        [-0.2, 0.14, 0.12], [0.2, 0.14, 0.12], [-0.22, 0.14, -0.34], [0.22, 0.14, -0.34],
      ].map(([x, y, z], i) => (
        <mesh key={i} position={[x, y, z]} castShadow>
          <capsuleGeometry args={[0.11, 0.1, 8, 16]} />
          {toy(i < 2 ? CREAM : TAN)}
        </mesh>
      ))}
      {/* coada */}
      <group position={[0, 0.62, -0.58]} rotation={[-0.9, wag, 0]}>
        <mesh position={[0, 0.14, 0]} castShadow>
          <capsuleGeometry args={[0.06, 0.18, 8, 12]} />
          {toy(TAN_D)}
        </mesh>
      </group>
      {/* zgarda și medalionul */}
      <mesh position={[0, 0.8, 0]} rotation={[Math.PI / 2 - 0.25, 0, 0]}>
        <torusGeometry args={[0.27, 0.045, 12, 40]} />
        <meshPhysicalMaterial color="#E23B4A" roughness={0.3} clearcoat={0.8} />
      </mesh>
      <mesh position={[0, 0.7, 0.29]}>
        <sphereGeometry args={[0.055, 16, 12]} />
        <meshPhysicalMaterial color="#F7C948" roughness={0.2} metalness={0.6} clearcoat={1} />
      </mesh>
      {/* capul */}
      <group position={[0, 1.18, 0.05]} rotation={[0.08 * bark, 0, tilt]}>
        <mesh scale={[1.08, 0.96, 1]} castShadow receiveShadow>
          <sphereGeometry args={[0.52, 48, 36]} />
          {toy(TAN)}
        </mesh>
        {/* pata de la ochi */}
        <mesh position={[0.2, 0.12, 0.34]} scale={[1, 1, 0.5]}>
          <sphereGeometry args={[0.2, 24, 18]} />
          {toy(TAN_D)}
        </mesh>
        {/* botul */}
        <mesh position={[0, -0.14, 0.38]} scale={[1.15, 0.82, 0.9]} castShadow>
          <sphereGeometry args={[0.24, 32, 24]} />
          {toy(CREAM)}
        </mesh>
        <mesh position={[0, -0.04, 0.6]} scale={[1.3, 0.9, 1]}>
          <sphereGeometry args={[0.07, 20, 16]} />
          <meshPhysicalMaterial color="#2A1408" roughness={0.15} clearcoat={1} clearcoatRoughness={0.05} />
        </mesh>
        {/* gura: deschisă când latră */}
        <mesh position={[0, -0.24, 0.55]} scale={[1, 0.4 + 0.9 * bark, 0.5]}>
          <sphereGeometry args={[0.07, 20, 14]} />
          <meshStandardMaterial color="#6E1F2B" roughness={0.6} />
        </mesh>
        <PupEye x={-0.19} look={look} blink={blink} />
        <PupEye x={0.19} look={look} blink={blink} />
        {/* obrajii */}
        {[-0.3, 0.3].map((x) => (
          <mesh key={x} position={[x, -0.1, 0.4]} rotation={[0, x * 1.6, 0]} scale={[1, 0.6, 0.3]}>
            <sphereGeometry args={[0.07, 16, 12]} />
            <meshBasicMaterial color="#FF9FA8" transparent opacity={0.55} depthWrite={false} />
          </mesh>
        ))}
        {/* urechile moi, care atârnă */}
        {[-1, 1].map((s) => (
          <group key={s} position={[s * 0.44, 0.26, -0.02]} rotation={[0, 0, s * (0.35 + ear)]}>
            <mesh position={[s * 0.06, -0.24, 0]} scale={[0.55, 1.15, 0.32]} castShadow>
              <sphereGeometry args={[0.24, 28, 20]} />
              {toy(BROWN, 0.55)}
            </mesh>
          </group>
        ))}
      </group>
    </group>
  );
};
