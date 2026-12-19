import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import storyJson from '../story.json';
import type {SceneDef, Story} from '../scene_engine/types';
import {Cinematic3D} from '../renderers/Cinematic3D';
import {InfographicScene} from '../renderers/InfographicScene';
import {MapScene} from '../renderers/MapScene';
import {TimelineScene} from '../renderers/TimelineScene';
import {FONT, clampN} from '../renderers/common';
import {sceneFrames} from './timeline';

export const story = storyJson as unknown as Story;

const Renderer: React.FC<{scene: SceneDef}> = ({scene}) => {
  switch (scene.renderer) {
    case 'infographic': return <InfographicScene scene={scene} story={story} />;
    case 'map': return <MapScene scene={scene} story={story} />;
    case 'timeline': return <TimelineScene scene={scene} story={story} />;
    default: return <Cinematic3D scene={scene} story={story} />;
  }
};

const Transition: React.FC<{type: string; dur: number; color: string}> = ({type, dur, color}) => {
  const f = useCurrentFrame(); const p = clampN(f / Math.max(1, dur), 0, 1); if (p >= 1 || type === 'cut') return null;
  if (type === 'flash') return <AbsoluteFill style={{background: '#fff', opacity: Math.pow(1 - p, 2)}} />;
  if (type === 'wipe') return <AbsoluteFill style={{background: color, transform: `translateX(${p * 105}%)`}} />;
  if (type === 'zoom') return <AbsoluteFill style={{background: '#000', opacity: (1 - p) * 0.6, transform: `scale(${1 + p * 0.1})`}} />;
  return <AbsoluteFill style={{background: '#000', opacity: 1 - p}} />;
};

const Subtitles: React.FC<{text: string; length: number}> = ({text, length}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const words = text.split(/\s+/).filter(Boolean); if (!words.length) return null;
  const chunks: string[][] = []; for (let i = 0; i < words.length; i += 4) chunks.push(words.slice(i, i + 4));
  const chars = words.reduce((a, w) => a + w.length + 1, 0); const span = Math.max(0.5, length);
  let acc = 0; const starts = words.map((w) => { const s = (acc / chars) * span; acc += w.length + 1; return s; });
  let wi = 0; for (let i = 0; i < words.length; i++) if (t >= starts[i]) wi = i;
  const ci = Math.floor(wi / 4); const chunk = chunks[ci];
  return (<div style={{position: 'absolute', left: 70, right: 70, bottom: 430, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 70, lineHeight: 1.12, color: '#fff', WebkitTextStroke: '12px #000', paintOrder: 'stroke fill'}}>
    {chunk.map((w, i) => <span key={i} style={{color: ci * 4 + i === wi ? '#ffe135' : '#fff'}}>{w} </span>)}</div>);
};

const Headline: React.FC<{text: string; hook: boolean}> = ({text, hook}) => {
  const f = useCurrentFrame(); const p = clampN(f / 8, 0, 1); const pop = hook ? 1 + (1 - p) * 0.25 : 1;
  return (<div style={{position: 'absolute', top: 210, left: 70, right: 70, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: hook ? 96 : 64, color: '#fff', opacity: p, transform: `scale(${pop})`, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', lineHeight: 1.05}}>{text}</div>);
};

export const Short: React.FC = () => {
  const frame = useCurrentFrame(); const {durationInFrames} = useVideoConfig(); const fr = sceneFrames(story);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {story.scenes.map((s, i) => {
        const td = Math.round((s.transition?.duration ?? 0.4) * story.video.fps); const tt = i === 0 ? 'fade' : s.transition?.type || 'fade';
        const narrLen = story.audio?.narration_lengths?.[s.id] ?? s.duration * 0.9;
        return (
          <Sequence key={s.id} from={fr[i].start} durationInFrames={fr[i].frames} name={`${i + 1}-${s.id}`}>
            <Renderer scene={s} />
            {s.caption && <Headline text={s.caption} hook={i === 0} />}
            <Subtitles text={s.narration} length={narrLen} />
            <Transition type={tt} dur={td} color={s.palette?.[0] || '#ffe135'} />
          </Sequence>);
      })}
      <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(frame / Math.max(1, durationInFrames - 1)) * 100}%`, background: '#ffe135'}} />
      {story.audio?.soundtrack && <Audio src={staticFile(story.audio.soundtrack)} />}
    </AbsoluteFill>
  );
};
