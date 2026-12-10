import React, {useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBox} from '@react-three/drei';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C} from '../brand';
import {TITLE} from '../fonts';
import {useCanvasTexture} from './useCanvasTexture';

// Generic warehouse club (no real logos): ribbed walls, entrance canopy, sign, loading docks,
// parking lot with lines, light poles, trees and cars that pull in.

const Car: React.FC<{p: [number, number, number]; c: string; delay: number}> = ({p, c, delay}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - delay, fps, config: {damping: 20}});
  return (
    <group position={[p[0], p[1], p[2] + (1 - s) * 6]}>
      <RoundedBox args={[0.62, 0.32, 1.2]} radius={0.1} smoothness={3} position={[0, 0.26, 0]} castShadow>
        <meshPhysicalMaterial attach="material" color={c} roughness={0.3} clearcoat={1} clearcoatRoughness={0.1} />
      </RoundedBox>
      <RoundedBox args={[0.56, 0.26, 0.66]} radius={0.08} smoothness={3} position={[0, 0.52, -0.05]} castShadow>
        <meshPhysicalMaterial attach="material" color="#2A3A33" roughness={0.1} metalness={0.2} clearcoat={1} />
      </RoundedBox>
      {[-0.33, 0.33].flatMap((x) =>
        [-0.38, 0.38].map((z) => (
          <mesh key={`${x}${z}`} position={[x, 0.13, z]} rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.13, 0.13, 0.1, 16]} />
            <meshStandardMaterial color="#1E1E1E" roughness={0.9} />
          </mesh>
        )),
      )}
    </group>
  );
};

const Tree: React.FC<{p: [number, number, number]; s?: number}> = ({p, s = 1}) => (
  <group position={p} scale={s}>
    <mesh position={[0, 0.4, 0]} castShadow>
      <cylinderGeometry args={[0.06, 0.08, 0.8, 8]} />
      <meshStandardMaterial color="#6B5440" />
    </mesh>
    <mesh position={[0, 1.15, 0]} castShadow>
      <icosahedronGeometry args={[0.55, 1]} />
      <meshStandardMaterial color={C.s1} roughness={0.8} flatShading />
    </mesh>
  </group>
);

const Pole: React.FC<{p: [number, number, number]}> = ({p}) => (
  <group position={p}>
    <mesh position={[0, 1.3, 0]} castShadow>
      <cylinderGeometry args={[0.04, 0.05, 2.6, 8]} />
      <meshStandardMaterial color="#8C9490" metalness={0.6} roughness={0.4} />
    </mesh>
    <RoundedBox args={[0.5, 0.08, 0.2]} radius={0.03} position={[0, 2.6, 0]}>
      <meshStandardMaterial attach="material" color="#8C9490" metalness={0.6} roughness={0.4} />
    </RoundedBox>
  </group>
);

export const Store3D: React.FC<{at?: number}> = ({at}) => {
  const cur = useCurrentFrame();
  const f = at ?? cur; // `at` pins the pose (thumbnails)
  const rise = interpolate(f, [0, 9], [0.4, 1], {extrapolateRight: 'clamp', easing: (t) => 1 - Math.pow(1 - t, 3)});
  const wall = useCanvasTexture(
    1024,
    256,
    (g) => {
      g.fillStyle = '#DCD6C8';
      g.fillRect(0, 0, 1024, 256);
      for (let x = 0; x < 1024; x += 16) {
        g.fillStyle = x % 32 ? '#D2CCBD' : '#E4DED1';
        g.fillRect(x, 0, 8, 256);
      }
    },
    'wall',
  );
  if (wall) {
    wall.wrapS = THREE.RepeatWrapping;
    wall.repeat.set(3, 1);
  }
  const sign = useCanvasTexture(
    1024,
    200,
    (g) => {
      g.fillStyle = C.accent;
      g.fillRect(0, 0, 1024, 200);
      g.fillStyle = C.bg;
      g.font = `700 120px "${TITLE}"`;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText('WAREHOUSE', 512, 108);
    },
    'sign',
  );
  const lot = useCanvasTexture(
    1024,
    1024,
    (g) => {
      g.fillStyle = '#26262B';
      g.fillRect(0, 0, 1024, 1024);
      g.strokeStyle = '#FFD600';
      g.lineWidth = 5;
      for (let r = 0; r < 3; r++)
        for (let k = 0; k <= 14; k++) {
          const x = 120 + k * 56;
          const y = 470 + r * 170;
          g.beginPath();
          g.moveTo(x, y);
          g.lineTo(x, y + 110);
          g.stroke();
        }
    },
    'lot',
  );
  const cars = useMemo(() => {
    const out: {p: [number, number, number]; c: string; d: number}[] = [];
    const cols = [C.accent, C.gold, C.s2, '#B8BDB9', C.s3, '#7A2E2E', '#F5F5F0'];
    let n = 0;
    for (let r = 0; r < 3; r++)
      for (let k = 0; k < 14; k++)
        if ((r * 14 + k * 7) % 5 !== 2) out.push({p: [-6.9 + k * 1.12 + 0.56, 0, 1.6 + r * 3.33], c: cols[n++ % cols.length], d: 10 + ((k * 7 + r * 3) % 20)});
    return out;
  }, []);
  return (
    <group position={[0, -1.6, -3]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, 4]} receiveShadow>
        <planeGeometry args={[18, 16]} />
        <meshStandardMaterial key={lot ? lot.uuid : "none"} map={lot ?? undefined} roughness={0.95} />
      </mesh>
      <group scale={[1, rise, 1]}>
        <mesh position={[0, 1.7, -3]} castShadow receiveShadow>
          <boxGeometry args={[15, 3.4, 6]} />
          <meshStandardMaterial key={wall ? wall.uuid : "none"} map={wall ?? undefined} roughness={0.85} />
        </mesh>
        <RoundedBox args={[15.3, 0.25, 6.3]} radius={0.05} position={[0, 3.45, -3]} castShadow>
          <meshStandardMaterial attach="material" color={C.fg} roughness={0.6} />
        </RoundedBox>
        <mesh position={[0, 2.75, 0.02]}>
          <planeGeometry args={[5.2, 1.0]} />
          <meshStandardMaterial key={sign ? sign.uuid : "none"} map={sign ?? undefined} roughness={0.5} />
        </mesh>
        {/* entrance canopy + glass */}
        <RoundedBox args={[4.2, 0.18, 1.4]} radius={0.05} position={[0, 1.85, 0.6]} castShadow>
          <meshStandardMaterial attach="material" color={C.accent} roughness={0.5} />
        </RoundedBox>
        <mesh position={[0, 0.85, 0.02]}>
          <planeGeometry args={[3.4, 1.7]} />
          <meshPhysicalMaterial color="#2C4A3C" roughness={0.05} metalness={0.3} clearcoat={1} />
        </mesh>
        {[-6.2, -5.0, 5.0, 6.2].map((x) => (
          <mesh key={x} position={[x, 0.75, 0.02]}>
            <planeGeometry args={[0.95, 1.5]} />
            <meshStandardMaterial color="#B7B0A0" roughness={0.6} />
          </mesh>
        ))}
      </group>
      {cars.map((c, i) => (
        <Car key={i} p={c.p} c={c.c} delay={c.d} />
      ))}
      {[-7.5, -2.5, 2.5, 7.5].map((x) => (
        <Pole key={x} p={[x, 0, 4.9]} />
      ))}
      {[-8.6, 8.6].flatMap((x) => [0, 3, 6, 9].map((z) => <Tree key={`${x}${z}`} p={[x, 0, z]} s={0.9 + ((z * 7) % 3) * 0.1} />))}
    </group>
  );
};
