import React from 'react';
import type {SceneSpec} from '../scene_engine/types';

export const TimelineScene: React.FC<{scene: SceneSpec; width: number; height: number; progress: number}> = ({
  scene,
  width,
  height,
  progress,
}) => {
  const items = scene.timeline ?? [];
  return (
    <div
      style={{
        width,
        height,
        background: 'linear-gradient(180deg, #111827 0%, #1f2937 100%)',
        color: '#f9fafb',
        fontFamily: 'sans-serif',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        padding: 90,
        boxSizing: 'border-box',
      }}
    >
      {items.map((item, i) => {
        const visible = progress >= i / Math.max(1, items.length) - 0.1;
        return (
          <div
            key={i}
            style={{
              opacity: visible ? 1 : 0.15,
              borderLeft: '6px solid #f59e0b',
              paddingLeft: 32,
              marginBottom: 48,
            }}
          >
            <div style={{fontSize: 42, fontWeight: 900, color: '#fbbf24'}}>{item.year}</div>
            <div style={{fontSize: 38, fontWeight: 700, marginTop: 6}}>{item.label}</div>
            {item.description && <div style={{fontSize: 28, color: '#cbd5e1', marginTop: 6}}>{item.description}</div>}
          </div>
        );
      })}
    </div>
  );
};
