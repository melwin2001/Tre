import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import type {SceneDef, Story} from '../scene_engine/types';
import {SceneBuilder} from '../scene_engine/SceneBuilder';

export const FONT = "'Helvetica Neue', Arial, 'Liberation Sans', 'DejaVu Sans', sans-serif";
export const clampN = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
export const fmt = (v: number, format?: string, unit?: string) => {
  let s: string;
  if (format === 'compact') s = Intl.NumberFormat('en', {notation: 'compact', maximumFractionDigits: 1}).format(v);
  else if (format === 'percent') s = `${Math.round(v * 10) / 10}%`;
  else if (format === 'decimal') s = (Math.round(v * 10) / 10).toLocaleString('en-US');
  else s = Math.round(v).toLocaleString('en-US');
  return unit && format !== 'percent' ? `${s} ${unit}` : s;
};
export const Backdrop: React.FC<{scene: SceneDef; story: Story}> = ({scene, story}) => {
  const {width, height} = useVideoConfig();
  const has3d = !!(scene.terrain || scene.objects?.length || scene.characters?.length || scene.sky);
  const pal = scene.palette?.length ? scene.palette : ['#101828', '#1b2b4a'];
  if (!has3d) return <AbsoluteFill style={{background: `linear-gradient(160deg, ${pal[0]}, ${pal[1] || pal[0]})`}} />;
  return (
    <AbsoluteFill style={{background: scene.background || '#000'}}>
      <ThreeCanvas width={width} height={height} shadows frameloop="never" gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}} camera={{fov: 50, near: 0.1, far: 1500, position: [0, 5, 15]}}>
        <SceneBuilder scene={scene} story={story} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
export const Panel: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <div style={{background: 'rgba(8,10,18,0.78)', borderRadius: 36, padding: 48, color: 'white', fontFamily: FONT, boxShadow: '0 10px 60px rgba(0,0,0,0.5)', ...style}}>{children}</div>
);
