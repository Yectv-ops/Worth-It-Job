import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C} from '../brand';
import {DISPLAY} from '../fonts';
import {Stage} from '../three/Stage';
import {Bill3D} from '../three/Bill';
import {Store3D} from '../three/Store';
import {PlaceholderBanner} from '../components/Frame';
import type {Episode} from '../types';

// 1280x720, made in code: one big number + 2-4 words (+ Penny if it fits), high contrast, noir.
export const Thumbnail: React.FC<{ep: Episode}> = ({ep}) => {
  const t = ep.thumbnail ?? {object: 'penny' as const, number: '$?', words: 'Worth it?', penny: 'shocked' as const};
  const pose = t.penny ?? 'shocked';
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 75% 55%, rgba(255,214,0,0.22), transparent 55%)`}} />
      {t.object !== 'penny' && (
        <AbsoluteFill style={{left: 420}}>
          {/* at: 3D objects animate in, so pin them at a settled pose. */}
          <Stage camera={[0, 1.2, 10.5]}>{t.object === 'store' ? <Store3D at={150} /> : <Bill3D at={30} />}</Stage>
        </AbsoluteFill>
      )}
      <Img
        src={staticFile(`penny/penny_${pose}.png`)}
        style={t.object === 'penny' ? {position: 'absolute', right: 70, bottom: 40, height: 560} : {position: 'absolute', right: 30, bottom: 20, height: 300}}
      />
      <div style={{position: 'absolute', left: 56, top: 70, fontFamily: DISPLAY, fontSize: 250, color: C.accent, lineHeight: 1, textShadow: '0 8px 0 rgba(0,0,0,0.6)'}}>{t.number}</div>
      <div style={{position: 'absolute', left: 60, top: 360, width: 700, fontFamily: DISPLAY, fontSize: 112, color: C.fg, lineHeight: 1.0, textTransform: 'uppercase'}}>{t.words}</div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 18, background: C.accent}} />
      {ep.placeholder && <PlaceholderBanner />}
    </AbsoluteFill>
  );
};
