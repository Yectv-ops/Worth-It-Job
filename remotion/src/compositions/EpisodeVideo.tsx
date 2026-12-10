import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {linearTiming, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {flip} from '@remotion/transitions/flip';
import {pushCut} from '@remotion/transitions/push-cut';
import {C, FPS} from '../brand';
import {TITLE} from '../fonts';
import {PlaceholderBanner} from '../components/Frame';
import {SceneView} from '../scenes';
import type {Episode, Scene} from '../types';

// Transition length. pipeline/eleven.py uses the same value to place narration (TRANSITION_S).
export const TRANSITION_FRAMES = 12;

export const transitionFor = (s: Scene, i: number): NonNullable<Scene['transition']> => {
  if (i === 0) return 'none';
  if (s.transition) return s.transition;
  if (s.type === 'chapter') return 'wipe';
  if (s.type === 'teaser') return 'flip';
  if (s.type === 'number' || s.type === 'bar') return 'push';
  return i % 2 ? 'fade' : 'slide';
};

const frames = (s: Scene) => Math.round(s.seconds * FPS);

export const episodeFrames = (ep: Episode) =>
  ep.scenes.reduce((a, s, i) => a + frames(s) - (transitionFor(s, i) === 'none' ? 0 : TRANSITION_FRAMES), 0);

const presentation = (t: string, i: number) => {
  const dirs = ['from-right', 'from-bottom', 'from-left'] as const;
  switch (t) {
    case 'slide': return slide({direction: dirs[i % 3]});
    case 'wipe': return wipe({direction: 'from-left'});
    case 'flip': return flip({direction: 'from-bottom'});
    case 'push': return pushCut({flashColor: C.accent});
    default: return fade();
  }
};

const Captions: React.FC<{ep: Episode}> = ({ep}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const c = ep.captions?.find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  return (
    <div style={{position: 'absolute', bottom: 520, left: 60, right: 60, textAlign: 'center'}}>
      <span style={{fontFamily: TITLE, fontWeight: 700, fontSize: 64, color: C.bg, background: C.accent, padding: '6px 18px', borderRadius: 10, boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone', lineHeight: 1.4}}>
        {c.text}
      </span>
    </div>
  );
};

export const EpisodeVideo: React.FC<{ep: Episode}> = ({ep}) => {
  const {width, height} = useVideoConfig();
  const vertical = height > width;
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <TransitionSeries>
        {ep.scenes.flatMap((s, i) => {
          const t = transitionFor(s, i);
          const out: React.ReactNode[] = [];
          if (t !== 'none')
            out.push(<TransitionSeries.Transition key={`t${s.id}`} presentation={presentation(t, i) as never} timing={linearTiming({durationInFrames: TRANSITION_FRAMES})} />);
          out.push(
            <TransitionSeries.Sequence key={s.id} durationInFrames={frames(s)} name={`${s.id} (${s.type})`}>
              <SceneView s={s} ep={ep} vertical={vertical} />
            </TransitionSeries.Sequence>,
          );
          return out;
        })}
      </TransitionSeries>
      {ep.audio && <Audio src={staticFile(ep.audio)} />}
      {vertical && <Captions ep={ep} />}
      {ep.placeholder && <PlaceholderBanner />}
    </AbsoluteFill>
  );
};
