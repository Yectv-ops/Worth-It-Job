import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, VERDICT} from '../brand';
import {DISPLAY, TITLE} from '../fonts';
import {Frame} from '../components/Frame';
import type {Scene} from '../types';

// The channel's signature ending (CLAUDE.md "Verdict stamp" + brand/mascot/README.md), same design as
// pipeline/sk/verdict.py: Penny pops in on a floor line, raises her stamp, and the big stamp slams down
// at LAND_S (pipeline/long/timeline.py VERDICT_LAND_S) with a short decaying screen shake and ink dust.
// The "thunk" is placed by pipeline/long/sfx.py. Penny is never redrawn or recoloured: the PNG cut-outs are used as is.
export const LAND_S = 1.2;

const POSES = {
  happy: 'penny/penny_happy.png',
  shocked: 'penny/penny_shocked.png',
  doubtful: 'penny/penny_doubtful.png',
  front: 'penny/penny_front.png',
} as const;

// Pop-in 0 -> 1.08 -> 1 in ~0.25 s, then a small idle bob (±6 px, ~1.5 s).
const usePennyMotion = (delay = 0) => {
  const f = useCurrentFrame() - delay;
  const {fps} = useVideoConfig();
  const t = f / fps;
  const pop = t < 0 ? 0 : t < 0.17 ? (t / 0.17) * 1.08 : t < 0.25 ? 1.08 - ((t - 0.17) / 0.08) * 0.08 : 1;
  const bob = t > 0.25 ? Math.sin(((t - 0.25) / 1.5) * Math.PI * 2) * 6 : 0;
  return {pop, bob};
};

// Small reaction in the corner of any scene (scene.penny). At most ~22% of the frame width, bottom-left,
// away from numbers (which sit centre/right) and away from the Shorts UI (right edge, bottom 300 px).
export const Penny: React.FC<{pose: keyof typeof POSES; vertical: boolean}> = ({pose, vertical}) => {
  const {pop, bob} = usePennyMotion(6);
  const w = vertical ? 230 : 250;
  return (
    <div style={{position: 'absolute', left: vertical ? 40 : 50, bottom: vertical ? 330 : 40, width: w, transform: `translateY(${bob}px) scale(${pop})`, transformOrigin: '50% 100%'}}>
      <Img src={staticFile(POSES[pose])} style={{width: '100%'}} />
    </div>
  );
};

export const Verdict: React.FC<{s: Scene; vertical: boolean}> = ({s, vertical}) => {
  const f = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const v = VERDICT[s.verdict ?? 'only_if'];
  const {pop, bob} = usePennyMotion(0);
  const land = LAND_S * fps;
  const raise = interpolate(f, [land - 14, land - 4, land], [0, -40, 10], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // stamp: from 2.2x above the screen to 1x at `land`, settles by +0.12 s
  const k = interpolate(f, [land - 5, land, land + 4], [2.2, 0.94, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const stampOn = f >= land - 5;
  const since = (f - land) / fps;
  const shake = since >= 0 && since < 0.22 ? Math.sin(f * 2.7) * 14 * (1 - since / 0.22) : 0;
  const dust = since >= 0 && since < 0.5 ? since / 0.5 : -1;
  const pennyW = vertical ? 300 : 330;
  const stampW = vertical ? 900 : 1100;
  const cy = vertical ? 760 : 430;
  const cond = spring({frame: f - land - 8, fps, config: {damping: 16}});
  return (
    <Frame tint={`${v.color}22`}>
      <div style={{position: 'absolute', inset: 0, transform: `translate(${shake}px, ${shake * 0.4}px)`}}>
        {/* visible from the first frame (no empty frames) */}
        <div style={{position: 'absolute', top: vertical ? 340 : 70, width: '100%', textAlign: 'center', fontFamily: DISPLAY, fontSize: vertical ? 72 : 64, color: C.fg}}>
          {s.title ?? 'WORTH IT?'}
        </div>
        {/* floor line Penny stands on */}
        <div style={{position: 'absolute', left: 0, right: 0, top: vertical ? 1560 : 1000, height: 3, background: 'rgba(255,255,255,0.08)'}} />
        <div
          style={{
            position: 'absolute',
            left: vertical ? 70 : 90,
            top: (vertical ? 1560 : 1000) - pennyW * 1.18,
            width: pennyW,
            // squash x1.06 / y0.9 for 0.12 s when the stamp lands
            transform: `translateY(${bob + raise * 0.3}px) scale(${pop * (since >= 0 && since < 0.12 ? 1.06 : 1)}, ${pop * (since >= 0 && since < 0.12 ? 0.9 : 1)})`,
            transformOrigin: '50% 100%',
          }}
        >
          <Img src={staticFile(s.penny ? `penny/penny_${s.penny}.png` : v.penny)} style={{width: '100%'}} />
        </div>
        {dust >= 0 &&
          Array.from({length: 14}).map((_, i) => {
            const a = (i / 14) * Math.PI * 2;
            const r = 120 + dust * 260;
            return (
              <div key={i} style={{position: 'absolute', left: width / 2 + Math.cos(a) * r * (stampW / 900), top: cy + Math.sin(a) * r * 0.45,
                width: 14 - dust * 8, height: 14 - dust * 8, borderRadius: '50%', background: v.color, opacity: 0.7 * (1 - dust)}} />
            );
          })}
        {stampOn && (
          <div
            style={{
              position: 'absolute',
              left: (width - stampW) / 2,
              top: cy - (vertical ? 150 : 140),
              width: stampW,
              textAlign: 'center',
              transform: `rotate(-7deg) scale(${k})`,
              opacity: interpolate(f, [land - 5, land - 2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
            }}
          >
            <div
              style={{
                display: 'inline-block',
                padding: vertical ? '18px 40px' : '16px 48px',
                border: `12px solid ${v.color}`,
                borderRadius: 22,
                color: v.color,
                fontFamily: DISPLAY,
                fontSize: vertical ? 132 : 150,
                lineHeight: 1.05,
                letterSpacing: 2,
                // rough "ink" edge
                filter: 'url(#roughen)',
                boxShadow: `0 0 40px ${v.color}55, inset 0 0 30px ${v.color}33`,
                background: 'rgba(0,0,0,0.35)',
              }}
            >
              {v.text}
            </div>
          </div>
        )}
        {s.verdict === 'only_if' && s.condition && (
          <div
            style={{
              position: 'absolute',
              left: vertical ? 60 : 460,
              right: vertical ? 60 : 160,
              top: cy + (vertical ? 170 : 160),
              textAlign: 'center',
              fontFamily: TITLE,
              fontWeight: 700,
              fontSize: vertical ? 58 : 56,
              color: C.fg,
              opacity: cond,
              transform: `translateY(${(1 - cond) * 30}px)`,
            }}
          >
            …{s.condition}
          </div>
        )}
      </div>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <filter id="roughen">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={5} />
          <feDisplacementMap in="SourceGraphic" scale={6} />
        </filter>
      </svg>
    </Frame>
  );
};
