import React, {useEffect, useMemo} from 'react';
import * as THREE from 'three';
import {useFrame, useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {interpolate, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {C} from '../brand';

type V3 = [number, number, number];

// Studio look without downloads: procedural RoomEnvironment for soft reflections,
// ACES tone mapping, one soft shadow-casting key light, shadow-only floor.
const Env: React.FC = () => {
  const {gl, scene} = useThree();
  useEffect(() => {
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.05;
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = 0.55;
    return () => {
      env.dispose();
      pm.dispose();
    };
  }, [gl, scene]);
  return null;
};

// Camera moves from `from` to `to` over the scene, always looking at `target`. Eased, never static.
const Rig: React.FC<{from: V3; to: V3; target: V3; fov: number}> = ({from, to, target, fov}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const {camera} = useThree();
  const t = interpolate(f, [0, Math.max(durationInFrames - 1, 1)], [0, 1], {easing: Easing.inOut(Easing.cubic), extrapolateRight: 'clamp'});
  const place = () => {
    camera.position.set(...(from.map((v, i) => v + (to[i] - v) * t) as V3));
    (camera as THREE.PerspectiveCamera).fov = fov;
    (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
    camera.lookAt(...target);
  };
  place();
  // r3f may re-apply camera props between React render and GL render; place again right before drawing.
  useFrame(place, -1);
  return null;
};

export const Stage: React.FC<{
  children: React.ReactNode;
  camera?: V3;
  cameraTo?: V3;
  target?: V3;
  fov?: number;
  floorY?: number;
}> = ({children, camera = [0, 2, 9], cameraTo, target = [0, 0, 0], fov = 35, floorY = -1.6}) => {
  const {width, height} = useVideoConfig();
  // stable object: a new one each frame makes r3f reset the camera position
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const cam = useMemo(() => ({position: camera, fov}), []);
  return (
    <ThreeCanvas width={width} height={height} camera={cam} shadows style={{background: 'transparent'}} gl={{antialias: true, preserveDrawingBuffer: true}}>
      <Env />
      <Rig from={camera} to={cameraTo ?? camera} target={target} fov={fov} />
      <hemisphereLight args={['#FFF6E0', '#3A3A40', 0.8]} />
      <directionalLight
        position={[4, 9, 6]}
        intensity={2.2}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-14}
        shadow-camera-right={14}
        shadow-camera-top={14}
        shadow-camera-bottom={-14}
        shadow-radius={6}
        shadow-bias={-0.0004}
      />
      <directionalLight position={[-6, 3, -4]} intensity={0.6} color={C.s3} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, floorY, 0]} receiveShadow>
        <planeGeometry args={[80, 80]} />
        <shadowMaterial opacity={0.45} />
      </mesh>
      {children}
    </ThreeCanvas>
  );
};
