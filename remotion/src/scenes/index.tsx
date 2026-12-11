import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, SLICE_COLORS} from '../brand';
import {DISPLAY, MONO, TITLE} from '../fonts';
import {Frame} from '../components/Frame';
import {HundredBar} from '../components/HundredBar';
import {SourceTag} from '../components/SourceTag';
import {Stage} from '../three/Stage';
import {Bill3D} from '../three/Bill';
import {Store3D} from '../three/Store';
import {Penny, Verdict} from './Verdict';
import type {Episode, Scene} from '../types';

// Frame 0 = thumbnail (CLAUDE.md content rule d): the first scene starts fully built (final number, no mid-count).
export const Settled = React.createContext(false);
const useF = () => {
  const f = useCurrentFrame();
  return React.useContext(Settled) ? f + 1000 : f;
};

const useIn = (delay = 0) => {
  const f = useF();
  const {fps} = useVideoConfig();
  return spring({frame: f - delay, fps, config: {damping: 20}});
};

const Big: React.FC<{children: React.ReactNode; size: number; delay?: number; mono?: boolean; color?: string}> = ({
  children,
  size,
  delay = 0,
  mono,
  color,
}) => {
  const f = useF();
  const {fps} = useVideoConfig();
  const style: React.CSSProperties = {
    fontFamily: mono ? MONO : DISPLAY,
    fontWeight: mono ? 700 : 400,
    fontSize: size,
    lineHeight: 1.08,
    letterSpacing: mono ? 0 : 0.5,
    color,
    textAlign: 'center',
  };
  // Kinetic type: each word rises in with a small stagger. Mono (numbers) lands as one block with a scale pop.
  if (typeof children !== 'string' || mono) {
    const p = spring({frame: f - delay, fps, config: {damping: 12, mass: 0.7}});
    return <div style={{...style, opacity: Math.min(p * 1.5, 1), transform: `translateY(${(1 - p) * 30}px) scale(${0.85 + 0.15 * p})`}}>{children}</div>;
  }
  return (
    <div style={style}>
      {children.split(' ').map((w, i) => {
        const p = spring({frame: f - delay - i * 3, fps, config: {damping: 16}});
        return (
          <span key={i} style={{display: 'inline-block', marginRight: '0.25em', opacity: p, transform: `translateY(${(1 - p) * 0.5}em)`}}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

type P = {s: Scene; ep: Episode; vertical: boolean};

// "$1.50" -> counts up from 0 while keeping prefix, decimals and suffix. Non-numeric text is returned as-is.
const useCountUp = (text: string | undefined, delay = 4, dur = 26) => {
  const f = useF();
  if (!text) return '';
  const m = text.match(/^([^0-9]*)([0-9][0-9,]*\.?[0-9]*)(.*)$/);
  if (!m) return text;
  const target = parseFloat(m[2].replace(/,/g, ''));
  const dec = (m[2].split('.')[1] ?? '').length;
  const t = interpolate(f, [delay, delay + dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: (x) => 1 - Math.pow(1 - x, 3)});
  const v = (target * t).toLocaleString('en-US', {minimumFractionDigits: dec, maximumFractionDigits: dec});
  return `${m[1]}${v}${m[3]}`;
};

const Title: React.FC<P> = ({s, vertical}) => (
  <Frame>
    <div style={{margin: 'auto', padding: 80, display: 'flex', flexDirection: 'column', gap: 24, alignItems: 'center'}}>
      {s.kicker && <Big size={vertical ? 40 : 34} mono color={C.accent}>{s.kicker}</Big>}
      <Big size={vertical ? 96 : 110} delay={6}>{s.title}</Big>
    </div>
  </Frame>
);

const Chapter: React.FC<P> = ({s, ep, vertical}) => {
  const n = ep.scenes.filter((x) => x.type === 'chapter').findIndex((x) => x.id === s.id) + 1;
  const f = useF();
  const w = interpolate(f, [0, 20], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <Frame dark>
      <div style={{margin: 'auto', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20}}>
        <div style={{fontFamily: MONO, fontSize: 36, color: C.gold}}>CHAPTER {n}</div>
        <div style={{height: 6, width: 400 * w, background: C.gold}} />
        <Big size={vertical ? 84 : 96} delay={8}>{s.title}</Big>
      </div>
    </Frame>
  );
};

const Bar: React.FC<P> = ({s, ep, vertical}) => (
  <Frame>
    <div style={{position: 'absolute', top: vertical ? 300 : 120, width: '100%'}}>
      {s.title && <Big size={vertical ? 64 : 64}>{s.title}</Big>}
    </div>
    <div style={{position: 'absolute', left: vertical ? 60 : 160, top: vertical ? 760 : 420}}>
      <HundredBar slices={ep.split.slices} upTo={s.upTo} highlight={s.highlight} width={vertical ? 960 : 1600} height={vertical ? 180 : 150} />
    </div>
  </Frame>
);

const NumberScene: React.FC<P> = ({s, vertical}) => {
  const f = useF();
  const count = useCountUp(s.value);
  const shake = f > 30 && f < 36 ? Math.sin(f * 3) * 4 : 0; // tiny thud when the count lands
  return (
    <Frame>
      <div style={{margin: 'auto', display: 'flex', flexDirection: 'column', gap: 30, alignItems: 'center', padding: 60}}>
        {s.title && <Big size={vertical ? 52 : 48}>{s.title}</Big>}
        <div style={{transform: `translateX(${shake}px)`}}>
          {/* fit long numbers to the frame width (mono glyph ≈ 0.6 em) */}
          <Big size={Math.min(vertical ? 200 : 240, ((vertical ? 980 : 1760) / Math.max((s.value ?? '').length, 1)) / 0.6)} mono color={C.accent} delay={4}>{count}</Big>
        </div>
        {s.comparison && <Big size={vertical ? 44 : 40} delay={20}>{s.comparison}</Big>}
      </div>
    </Frame>
  );
};

const Bars: React.FC<P> = ({s, vertical}) => {
  const f = useF();
  const {fps} = useVideoConfig();
  const d = s.data ?? [];
  const max = Math.max(...d.map((x) => x.value), 1);
  const W = vertical ? 700 : 1000;
  return (
    <Frame>
      <div style={{position: 'absolute', top: vertical ? 280 : 90, width: '100%'}}>{s.title && <Big size={56}>{s.title}</Big>}</div>
      <div style={{position: 'absolute', left: vertical ? 60 : 260, top: vertical ? 560 : 560 - (d.length * 112) / 2, display: 'flex', flexDirection: 'column', gap: 40}}>
        {d.map((x, i) => {
          const p = spring({frame: f - 6 - i * 8, fps, config: {damping: 18}});
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 20}}>
              <div style={{width: vertical ? 260 : 340, fontSize: vertical ? 34 : 40, textAlign: 'right'}}>{x.label}</div>
              <div
                style={{
                  height: vertical ? 64 : 76,
                  width: (x.value / max) * W * p,
                  background: `linear-gradient(90deg, ${SLICE_COLORS[i % SLICE_COLORS.length]}, ${SLICE_COLORS[(i + 1) % SLICE_COLORS.length]})`,
                  borderRadius: 12,
                  boxShadow: '0 10px 24px rgba(0,0,0,0.5), inset 0 2px 0 rgba(255,255,255,0.25)',
                }}
              />
              <div style={{fontFamily: MONO, fontSize: vertical ? 34 : 42, fontWeight: 700, opacity: p}}>
                {s.unit === '$' ? '$' : ''}
                {(Math.round(x.value * p * (Number.isInteger(x.value) ? 1 : 100)) / (Number.isInteger(x.value) ? 1 : 100)).toLocaleString('en-US')}
                {s.unit && s.unit !== '$' ? s.unit : ''}
              </div>
            </div>
          );
        })}
      </div>
    </Frame>
  );
};

const Line: React.FC<P> = ({s, vertical}) => {
  const f = useF();
  const d = s.data ?? [];
  const W = vertical ? 900 : 1500;
  const H = vertical ? 700 : 600;
  const max = Math.max(...d.map((x) => x.value), 1) * 1.15;
  const pts = d.map((x, i) => [(i / Math.max(d.length - 1, 1)) * W, H - (x.value / max) * H] as const);
  const prog = interpolate(f, [5, 60], [0, 1], {extrapolateRight: 'clamp'});
  const path = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]},${p[1]}`).join(' ');
  return (
    <Frame>
      <div style={{position: 'absolute', top: vertical ? 280 : 70, width: '100%'}}>{s.title && <Big size={56}>{s.title}</Big>}</div>
      <svg width={W + 100} height={H + 80} style={{position: 'absolute', left: vertical ? 40 : 210, top: vertical ? 620 : 230}}>
        <g transform="translate(40,20)">
          <defs>
            <linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={C.s2} stopOpacity={0.55} />
              <stop offset="100%" stopColor={C.s3} stopOpacity={0} />
            </linearGradient>
            <clipPath id="reveal">
              <rect x={0} y={-20} width={W * prog} height={H + 40} />
            </clipPath>
          </defs>
          <path d={`${path} L${W},${H} L0,${H} Z`} fill="url(#area)" clipPath="url(#reveal)" />
          {[0.25, 0.5, 0.75].map((g) => (
            <line key={g} x1={0} y1={H * g} x2={W} y2={H * g} stroke={C.fg} strokeOpacity={0.08} strokeWidth={2} />
          ))}
          <line x1={0} y1={H} x2={W} y2={H} stroke={C.fg} strokeWidth={3} />
          <path d={path} fill="none" stroke={C.accent} strokeWidth={10} strokeLinejoin="round" strokeLinecap="round" clipPath="url(#reveal)" />
          {pts.map((p, i) =>
            i / Math.max(d.length - 1, 1) <= prog ? (
              <g key={i}>
                <circle cx={p[0]} cy={p[1]} r={12} fill={C.gold} stroke={C.fg} strokeWidth={3} />
                <text x={p[0]} y={H + 50} textAnchor="middle" fontFamily={MONO} fontSize={28} fill={C.fg}>{d[i].label}</text>
              </g>
            ) : null,
          )}
        </g>
      </svg>
    </Frame>
  );
};

// 100 squares = your $100. Squares drop in category by category; legend counts up beside them.
const Waffle: React.FC<P> = ({s, vertical}) => {
  const f = useF();
  const {fps} = useVideoConfig();
  const d = s.data ?? [];
  // largest-remainder rounding so the grid always has exactly 100 squares
  const floors = d.map((x) => Math.floor(x.value));
  let left = 100 - floors.reduce((a, b) => a + b, 0);
  d.map((x, i) => ({i, r: x.value - floors[i]})).sort((a, b) => b.r - a.r).forEach(({i}) => { if (left > 0) { floors[i]++; left--; } });
  const cells: number[] = [];
  floors.forEach((n, i) => { for (let k = 0; k < n; k++) cells.push(i); });
  const colors = [C.accent, C.s1, C.s2, C.gold, C.s3];
  const cell = vertical ? 78 : 72;
  const gap = vertical ? 10 : 8;
  const hl = s.highlight;
  return (
    <Frame>
      <div style={{position: 'absolute', top: vertical ? 220 : 80, width: '100%'}}>{s.title && <Big size={vertical ? 58 : 54}>{s.title}</Big>}</div>
      <div style={{position: 'absolute', left: vertical ? (1080 - (cell * 10 + gap * 9)) / 2 : 180, top: vertical ? 420 : 200, display: 'grid', gridTemplateColumns: `repeat(10, ${cell}px)`, gap}}>
        {cells.map((c, k) => {
          const p = spring({frame: f - 8 - c * 10 - (k % 10) * 0.6 - Math.floor(k / 10) * 0.4, fps, config: {damping: 14, stiffness: 160}});
          const dim = hl !== undefined && hl !== c ? 0.35 : 1;
          return (
            <div key={k} style={{width: cell, height: cell, borderRadius: cell * 0.18, background: colors[c % colors.length], opacity: p * dim,
              transform: `translateY(${(1 - p) * -40}px) scale(${0.6 + 0.4 * p})`,
              boxShadow: '0 6px 14px rgba(0,0,0,0.5), inset 0 2px 0 rgba(255,255,255,0.28)'}} />
          );
        })}
      </div>
      <div style={{position: 'absolute', left: vertical ? 80 : 1060, top: vertical ? 1340 : 390, display: 'flex', flexDirection: 'column', gap: vertical ? 22 : 34}}>
        {d.map((x, i) => {
          const p = spring({frame: f - 14 - i * 10, fps, config: {damping: 18}});
          const dim = hl !== undefined && hl !== i ? 0.4 : 1;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, opacity: p * dim, transform: `translateX(${(1 - p) * 40}px)`}}>
              <div style={{width: 34, height: 34, borderRadius: 8, background: colors[i % colors.length]}} />
              <div style={{fontFamily: MONO, fontWeight: 700, fontSize: vertical ? 40 : 46, color: C.fg, width: vertical ? 170 : 190}}>${(x.value * p).toFixed(0)}</div>
              <div style={{fontFamily: TITLE, fontSize: vertical ? 36 : 38, color: C.fg}}>{x.label}</div>
            </div>
          );
        })}
      </div>
    </Frame>
  );
};

const Photo: React.FC<P> = ({s, vertical}) => {
  const f = useF();
  const {durationInFrames} = useVideoConfig();
  const z = interpolate(f, [0, durationInFrames], [1.05, 1.2]);
  if (!s.photo) return <Title s={{...s, title: s.title ?? '(photo missing)'}} ep={{} as Episode} vertical={vertical} />;
  return (
    <Frame dark>
      <Img src={staticFile(s.photo.file)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`}} />
      {(s.labels ?? []).map((l, i) => (
        <div key={i} style={{position: 'absolute', left: `${l.x}%`, top: `${l.y}%`, background: C.bg, color: C.fg, padding: '10px 18px', borderRadius: 8, fontSize: 34, fontWeight: 700, opacity: interpolate(f, [15 + i * 10, 25 + i * 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
          {l.text}
        </div>
      ))}
      <div style={{position: 'absolute', left: 30, bottom: 24, fontFamily: MONO, fontSize: 18, color: C.bg, opacity: 0.85}}>Photo: {s.photo.credit}</div>
    </Frame>
  );
};

type V3 = [number, number, number];
const ThreeWrap: React.FC<P & {children: React.ReactNode; camera?: V3; cameraTo?: V3; target?: V3}> = ({s, vertical, children, camera, cameraTo, target}) => {
  const z = vertical ? 1.6 : 1; // vertical frames need the camera further back
  const sc = (v?: V3) => (v ? ([v[0], v[1], v[2] * z] as V3) : undefined);
  return (
    <Frame>
      <Stage camera={sc(camera) ?? [0.6, 1.2, 9 * z]} cameraTo={sc(cameraTo) ?? [-0.6, 0.8, 8 * z]} target={target}>
        {children}
      </Stage>
      {s.title && (
        <div style={{position: 'absolute', bottom: vertical ? 420 : 90, width: '100%', display: 'flex', justifyContent: 'center'}}>
          <div style={{background: 'rgba(11,11,13,0.82)', padding: '10px 36px', borderRadius: 14, borderLeft: `8px solid ${C.accent}`}}>
            <Big size={64} delay={12}>{s.title}</Big>
          </div>
        </div>
      )}
    </Frame>
  );
};

const Summary: React.FC<P> = ({s, ep, vertical}) => (
  <Frame>
    <div style={{position: 'absolute', top: vertical ? 300 : 110, width: '100%'}}>
      <Big size={vertical ? 80 : 84}>{s.title ?? 'Where every $100 goes'}</Big>
    </div>
    <div style={{position: 'absolute', left: vertical ? 60 : 160, top: vertical ? 760 : 400}}>
      <HundredBar slices={ep.split.slices} width={vertical ? 960 : 1600} stagger={8} />
    </div>
  </Frame>
);

const Teaser: React.FC<P> = ({s, vertical}) => (
  <Frame dark>
    <div style={{margin: 'auto', display: 'flex', flexDirection: 'column', gap: 24, alignItems: 'center', padding: 80}}>
      <Big size={34} mono color={C.gold}>NEXT</Big>
      <Big size={vertical ? 72 : 80} delay={6}>{s.title}</Big>
    </div>
  </Frame>
);

// "Real hourly pay": pay ÷ hours = $/h, worked out line by line (data[0] = pay, data[1] = hours). The channel's
// own calculation, so the arithmetic is shown, not just the answer.
const Hourly: React.FC<P> = ({s, vertical}) => {
  const f = useF();
  const {fps} = useVideoConfig();
  const [pay, hours] = s.data ?? [{label: 'Pay', value: 0}, {label: 'Hours', value: 1}];
  const rate = pay.value / Math.max(hours.value, 1e-9);
  const res = useCountUp(s.value ?? `$${rate.toFixed(2)}`, 34, 30);
  const row = (i: number, label: string, v: string, color: string) => {
    const p = spring({frame: f - 4 - i * 12, fps, config: {damping: 16}});
    return (
      <div key={i} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 40, opacity: p, transform: `translateX(${(1 - p) * -60}px)`}}>
        <span style={{fontSize: vertical ? 40 : 44, color: C.fg}}>{label}</span>
        <span style={{fontFamily: MONO, fontWeight: 700, fontSize: vertical ? 64 : 72, color}}>{v}</span>
      </div>
    );
  };
  const lineW = interpolate(f, [26, 36], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Frame>
      <div style={{position: 'absolute', top: vertical ? 280 : 90, width: '100%'}}>{s.title && <Big size={vertical ? 60 : 64}>{s.title}</Big>}</div>
      <div style={{position: 'absolute', left: vertical ? 90 : 360, right: vertical ? 90 : 360, top: vertical ? 620 : 300, display: 'flex', flexDirection: 'column', gap: 26}}>
        {row(0, pay.label, `$${pay.value.toLocaleString('en-US')}`, C.accent)}
        {row(1, `÷ ${hours.label}`, hours.value.toLocaleString('en-US'), C.fg)}
        <div style={{height: 6, width: `${lineW * 100}%`, background: C.gold}} />
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          <span style={{fontFamily: DISPLAY, fontSize: vertical ? 56 : 60, color: C.gold, opacity: lineW, whiteSpace: 'nowrap'}}>REAL HOURLY PAY</span>
          <span style={{fontFamily: MONO, fontWeight: 700, fontSize: vertical ? 110 : 130, color: C.accent, opacity: lineW}}>{res}{s.unit ?? '/h'}</span>
        </div>
        {s.comparison && <Big size={vertical ? 40 : 40} delay={64}>{s.comparison}</Big>}
      </div>
    </Frame>
  );
};

export const SceneView: React.FC<P> = (p) => {
  const {s, vertical} = p;
  const first = p.ep.scenes?.[0]?.id === s.id;
  let body: React.ReactNode;
  switch (s.type) {
    case 'title': body = <Title {...p} />; break;
    case 'chapter': body = <Chapter {...p} />; break;
    case 'bar': body = <Bar {...p} />; break;
    case 'number': body = <NumberScene {...p} />; break;
    case 'bars': body = <Bars {...p} />; break;
    case 'line': body = <Line {...p} />; break;
    case 'waffle': body = <Waffle {...p} />; break;
    case 'photo': body = <Photo {...p} />; break;
    case 'three-bill': body = <ThreeWrap {...p}><Bill3D pieces={p.ep.split.slices.map((x) => x.value)} /></ThreeWrap>; break;
    case 'three-store': body = <ThreeWrap {...p} camera={[10, 8, 19]} cameraTo={[-6, 4.5, 16]} target={[0, -0.5, -2]}><Store3D /></ThreeWrap>; break;
    case 'hourly': body = <Hourly {...p} />; break;
    case 'verdict': body = <Verdict s={s} vertical={vertical} />; break;
    case 'summary': body = <Summary {...p} />; break;
    case 'teaser': body = <Teaser {...p} />; break;
  }
  return (
    <Settled.Provider value={first}>
      {body}
      {s.penny && s.type !== 'verdict' && <Penny pose={s.penny} vertical={vertical} />}
      {s.source && <SourceTag figure={s.source.figure} ref_={s.source.ref} vertical={vertical} />}
    </Settled.Provider>
  );
};
