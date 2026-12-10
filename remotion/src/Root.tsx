import React from 'react';
import {Composition, Still} from 'remotion';
import {FPS, LONG, SHORT, THUMB} from './brand';
import './fonts';
import {EpisodeVideo, episodeFrames} from './compositions/EpisodeVideo';
import {Thumbnail} from './compositions/Thumbnail';
import {episode, type Episode} from './types';
import demo from './demo-episode.json';

// Render a real episode with: --props=../work/<slug>/episode.json (wrapped as {"ep": ...}) — see pipeline/render.sh
const defaultEp = episode.parse(demo);
const schema = episode;
type Props = {ep: Episode};

const meta = ({props}: {props: Props}) => ({durationInFrames: Math.max(episodeFrames(episode.parse(props.ep)), 1)});

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="LongVideo" component={EpisodeVideo} fps={FPS} {...LONG} durationInFrames={1} defaultProps={{ep: defaultEp}} calculateMetadata={meta} />
    <Composition id="Short" component={EpisodeVideo} fps={FPS} {...SHORT} durationInFrames={1} defaultProps={{ep: defaultEp}} calculateMetadata={meta} />
    <Still id="Thumbnail" component={Thumbnail} {...THUMB} defaultProps={{ep: defaultEp}} />
  </>
);
void schema;
