import {useEffect, useState} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {continueRender, delayRender} from 'remotion';

// Canvas-drawn texture that waits for the brand fonts, so labels never render in a fallback font.
// ThreeCanvas only draws on frame changes, so once the texture is in we draw once more (advance)
// before releasing the render.
export const useCanvasTexture = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, key: string) => {
  const [tex, setTex] = useState<THREE.CanvasTexture | null>(null);
  const [handle] = useState(() => delayRender(`texture ${key}`));
  const {advance} = useThree();
  useEffect(() => {
    let alive = true;
    document.fonts.ready.then(() => {
      if (!alive) return;
      const cv = document.createElement('canvas');
      cv.width = w;
      cv.height = h;
      draw(cv.getContext('2d')!);
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      setTex(t);
    });
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  useEffect(() => {
    if (!tex) return;
    advance(performance.now());
    continueRender(handle);
  }, [tex, advance, handle]);
  return tex;
};
