import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {SceneDef, Story} from '../scene_engine/types';
import {Backdrop, FONT, Panel, clampN} from './common';

export const TimelineScene: React.FC<{scene: SceneDef; story: Story}> = ({scene, story}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const t = frame / fps;
  const ev = (scene.overlay?.events || []).slice(0, 6); const step = Math.max(0.5, (scene.duration * 0.8) / Math.max(1, ev.length));
  const prog = clampN(t / (step * Math.max(1, ev.length)), 0, 1);
  return (
    <AbsoluteFill>
      <Backdrop scene={scene} story={story} />
      <AbsoluteFill style={{justifyContent: 'flex-start', padding: '0 60px', paddingTop: 340}}>
        <Panel style={{padding: '56px 56px 40px'}}>
          {scene.overlay?.title && <div style={{fontSize: 52, fontWeight: 900, textAlign: 'center', marginBottom: 44, fontFamily: FONT}}>{scene.overlay.title}</div>}
          <div style={{position: 'relative', paddingLeft: 70}}>
            <div style={{position: 'absolute', left: 22, top: 10, bottom: 10, width: 8, borderRadius: 4, background: 'rgba(255,255,255,0.15)'}}>
              <div style={{width: '100%', height: `${prog * 100}%`, borderRadius: 4, background: '#ffe135'}} /></div>
            {ev.map((e, i) => { const a = clampN((t - i * step) / 0.5, 0, 1); return (
              <div key={i} style={{opacity: a, transform: `translateX(${(1 - a) * 60}px)`, marginBottom: 40, position: 'relative'}}>
                <div style={{position: 'absolute', left: -62, top: 12, width: 26, height: 26, borderRadius: 13, background: '#ffe135', border: '5px solid #0b0f1a'}} />
                <div style={{fontSize: 40, fontWeight: 900, color: '#ffe135'}}>{e.when}</div>
                <div style={{fontSize: 44, fontWeight: 800}}>{e.title}</div>
                {e.detail && <div style={{fontSize: 32, opacity: 0.75, marginTop: 6}}>{e.detail}</div>}</div>); })}
          </div>
        </Panel>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
