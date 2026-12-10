import React, {useMemo} from 'react';
import * as THREE from 'three';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C} from '../brand';
import {MONO} from '../fonts';
import {useCanvasTexture} from './useCanvasTexture';

// Stylised $100 bill (no real currency artwork) as a gently curved paper sheet.
const drawBill = (g: CanvasRenderingContext2D) => {
  const W = 2048;
  const H = 872;
  g.fillStyle = '#CFE0CF';
  g.fillRect(0, 0, W, H);
  g.strokeStyle = '#BDD3BF';
  g.lineWidth = 2;
  for (let i = -H; i < W; i += 30) {
    g.beginPath();
    g.moveTo(i, 0);
    g.lineTo(i + H * 0.4, H);
    g.stroke();
  }
  g.strokeStyle = '#1F5A3A';
  g.lineWidth = 28;
  g.strokeRect(40, 40, W - 80, H - 80);
  g.lineWidth = 6;
  g.strokeRect(90, 90, W - 180, H - 180);
  g.beginPath();
  g.arc(W / 2, H / 2, 240, 0, Math.PI * 2);
  g.fillStyle = C.s3;
  g.fill();
  g.stroke();
  g.fillStyle = '#1F5A3A';
  g.font = `700 220px "${MONO}"`;
  g.textBaseline = 'top';
  g.fillText('100', 140, 120);
  g.textAlign = 'right';
  g.textBaseline = 'bottom';
  g.fillText('100', W - 140, H - 120);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = `700 300px "${MONO}"`;
  g.fillText('$', W / 2, H / 2 + 10);
};

const Piece: React.FC<{u0: number; u1: number; W: number; H: number; tex: THREE.Texture | null; curl: number}> = ({u0, u1, W, H, tex, curl}) => {
  const geo = useMemo(() => {
    const w = (u1 - u0) * W;
    const g = new THREE.PlaneGeometry(w, H, 24, 8);
    const pos = g.attributes.position as THREE.BufferAttribute;
    const uv = g.attributes.uv as THREE.BufferAttribute;
    for (let k = 0; k < pos.count; k++) {
      const gx = pos.getX(k) + (u0 + u1) * W / 2 - W / 2; // global x
      pos.setZ(k, Math.sin(gx * 0.9) * curl);
      uv.setX(k, u0 + uv.getX(k) * (u1 - u0));
    }
    g.computeVertexNormals();
    return g;
  }, [u0, u1, W, H, curl]);
  return (
    <mesh geometry={geo} castShadow>
      <meshPhysicalMaterial key={tex ? tex.uuid : "none"} map={tex ?? undefined} color={tex ? '#FFFFFF' : '#CFE0CF'} roughness={0.7} sheen={0.3} side={THREE.DoubleSide} />
    </mesh>
  );
};

// pieces: dollar values of each slice (sum ~100). The bill tumbles in, then splits along x.
export const Bill3D: React.FC<{pieces?: number[]; splitAt?: number; at?: number}> = ({pieces = [100], splitAt = 45, at}) => {
  const cur = useCurrentFrame();
  const f = at ?? cur; // `at` pins the pose (thumbnails)
  const {fps} = useVideoConfig();
  const tex = useCanvasTexture(2048, 872, drawBill, 'bill');
  const W = 6.2;
  const H = 2.64;
  const enter = spring({frame: f, fps, config: {damping: 14}});
  const total = pieces.reduce((a, b) => a + b, 0);
  let acc = 0;
  return (
    <group rotation={[-0.25 + 0.25 * enter, (1 - enter) * Math.PI * 1.5 + Math.sin(f / 50) * 0.08, 0]} position={[0, (1 - enter) * 4 + 0.3, 0]}>
      {pieces.map((p, i) => {
        const u0 = acc / total;
        acc += p;
        const u1 = acc / total;
        const split = spring({frame: f - splitAt - i * 3, fps, config: {damping: 15}});
        const cx = -W / 2 + ((u0 + u1) * W) / 2;
        const off = (i - (pieces.length - 1) / 2) * 0.38 * split;
        return (
          <group key={i} position={[cx + off, Math.sin(i * 1.7) * 0.22 * split, i * 0.02 * split]} rotation={[0, (i - 2) * 0.08 * split, (i - 2) * 0.03 * split]}>
            <Piece u0={u0} u1={u1} W={W} H={H} tex={tex} curl={0.06 + 0.04 * Math.sin(f / 20)} />
          </group>
        );
      })}
    </group>
  );
};
