import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {C} from '../brand';
import {MONO} from '../fonts';

// Exact figure + source, small in the lower corner. Never narrated.
export const SourceTag: React.FC<{figure: string; ref_: string; vertical?: boolean}> = ({figure, ref_, vertical}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [10, 25], [0, 0.85], {extrapolateRight: 'clamp', extrapolateLeft: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        right: vertical ? 40 : 56,
        bottom: vertical ? 300 : 40,
        maxWidth: vertical ? 700 : 900,
        textAlign: 'right',
        fontFamily: MONO,
        fontSize: vertical ? 22 : 20,
        color: C.fg,
        opacity: o,
        lineHeight: 1.35,
        overflowWrap: 'anywhere',
        left: vertical ? 40 : 'auto',
      }}
    >
      <div style={{fontWeight: 700}}>{figure}</div>
      <div style={{opacity: 0.7}}>Source: {ref_}</div>
    </div>
  );
};
