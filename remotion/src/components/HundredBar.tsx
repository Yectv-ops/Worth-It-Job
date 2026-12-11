import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, SLICE_COLORS} from '../brand';
import {MONO, TITLE} from '../fonts';
import type {Slice} from '../types';

// The signature visual: a $100 bill-shaped bar split into slices.
// Slices appear one by one (every `stagger` frames) up to `upTo`.
export const HundredBar: React.FC<{
  slices: Slice[];
  upTo?: number;
  highlight?: number;
  width: number;
  height?: number;
  stagger?: number;
  showLabels?: boolean;
}> = ({slices, upTo, highlight, width, height = 150, stagger = 12, showLabels = true}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = upTo ?? slices.length;
  const narrow = width < 1200; // vertical Short: one label row per slice, no overlap
  const total = slices.reduce((a, s) => a + s.value, 0);
  let x = 0;
  return (
    <div style={{position: 'relative', width, height: height + (showLabels ? (narrow ? 30 + slices.length * 76 : 120) : 0)}}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          height,
          borderRadius: 14,
          border: `3px solid ${C.accent}`,
          background: C.panel,
          overflow: 'hidden',
        }}
      >
        {slices.map((s, i) => {
          const w = (s.value / total) * width;
          const left = x;
          x += w;
          if (i >= n) return null;
          const p = spring({frame: f - i * stagger, fps, config: {damping: 18}});
          const dim = highlight !== undefined && highlight !== i ? 0.35 : 1;
          return (
            <div
              key={i}
              style={{
                position: 'absolute',
                left,
                top: 0,
                width: w * p,
                height,
                background: s.profit ? C.gold : SLICE_COLORS[i % SLICE_COLORS.length],
                borderRight: `3px solid ${C.bg}`,
                opacity: dim,
              }}
            />
          );
        })}
        <div
          style={{
            position: 'absolute',
            left: 24,
            top: height / 2 - 34,
            fontFamily: MONO,
            fontSize: 56,
            fontWeight: 700,
            color: C.bg,
            textShadow: `0 2px 0 ${C.fg}`,
          }}
        >
          $100
        </div>
      </div>
      {showLabels &&
        (() => {
          let lx = 0;
          return slices.map((s, i) => {
            const w = (s.value / total) * width;
            const left = lx;
            lx += w;
            if (i >= n) return null;
            const o = interpolate(f - i * stagger, [8, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
            return (
              <div
                key={i}
                style={{
                  position: 'absolute',
                  left: narrow ? 0 : left,
                  top: narrow ? height + 18 + i * 76 : height + 14 + (i % 2) * 64,
                  ...(narrow ? {display: 'flex', alignItems: 'baseline', gap: 14, whiteSpace: 'nowrap' as const} : {}),
                  width: narrow ? 'auto' : Math.max(w, 160),
                  opacity: o * (highlight !== undefined && highlight !== i ? 0.4 : 1),
                  fontFamily: TITLE,
                  color: C.fg,
                }}
              >
                <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 36}}>${s.value.toFixed(s.value < 10 ? 2 : 0)}</div>
                <div style={{fontSize: 26}}>{s.label}</div>
              </div>
            );
          });
        })()}
    </div>
  );
};
