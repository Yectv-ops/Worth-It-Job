import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C} from '../brand';
import {TITLE} from '../fonts';

// Noir background: near-black with a drifting warm glow and a faint moving grid (like sk.fin.bg_grid),
// so even text-only scenes keep moving. `dark` = deeper variant for chapter / teaser cards.
export const Frame: React.FC<{children: React.ReactNode; dark?: boolean; tint?: string}> = ({children, dark, tint}) => {
  const f = useCurrentFrame();
  const x = 50 + Math.sin(f / 90) * 14;
  const y = 40 + Math.cos(f / 110) * 10;
  const glow = tint ?? (dark ? 'rgba(255,122,0,0.16)' : 'rgba(255,214,0,0.10)');
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: TITLE, color: C.fg}}>
      <AbsoluteFill
        style={{
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.045) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.045) 2px, transparent 2px)',
          backgroundSize: '80px 80px',
          backgroundPosition: `${(f * 0.6) % 80}px ${(f * 0.3) % 80}px`,
        }}
      />
      <AbsoluteFill style={{background: `radial-gradient(circle at ${x}% ${y}%, ${glow}, transparent 60%)`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.65))'}} />
      {children}
    </AbsoluteFill>
  );
};

export const PlaceholderBanner: React.FC = () => (
  <div
    style={{
      position: 'absolute',
      top: 0,
      left: 0,
      right: 0,
      padding: 8,
      background: '#B3261E',
      color: 'white',
      fontFamily: 'monospace',
      fontSize: 24,
      textAlign: 'center',
      zIndex: 100,
    }}
  >
    PLACEHOLDER NUMBERS — NOT FOR PUBLISHING
  </div>
);
