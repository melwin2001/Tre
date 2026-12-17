import React from 'react';
import type {SceneSpec} from '../scene_engine/types';

export const InfographicScene: React.FC<{scene: SceneSpec; width: number; height: number; progress: number}> = ({
  scene,
  width,
  height,
  progress,
}) => {
  const items = scene.dataViz?.items ?? [];
  const max = Math.max(1, ...items.map((it) => it.value));
  const bg = scene.environment?.skyTop ?? '#0f172a';

  return (
    <div
      style={{
        width,
        height,
        background: `linear-gradient(180deg, ${bg} 0%, #1e293b 100%)`,
        color: '#f8fafc',
        fontFamily: 'sans-serif',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        padding: 80,
        boxSizing: 'border-box',
      }}
    >
      <div style={{fontSize: 56, fontWeight: 900, marginBottom: 48}}>
        {scene.dataViz?.title ?? scene.purpose ?? 'Key Data'}
      </div>
      {items.map((item, i) => {
        const pct = (item.value / max) * Math.min(1, progress * 1.4) * 100;
        return (
          <div key={i} style={{marginBottom: 40}}>
            <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 36, fontWeight: 700, marginBottom: 12}}>
              <span>{item.label}</span>
              <span>{item.value.toLocaleString()} {scene.dataViz?.unit ?? ''}</span>
            </div>
            <div style={{height: 44, background: 'rgba(255,255,255,0.12)', borderRadius: 12, overflow: 'hidden'}}>
              <div style={{height: '100%', width: `${pct}%`, background: item.color ?? '#38bdf8', borderRadius: 12}} />
            </div>
          </div>
        );
      })}
    </div>
  );
};
