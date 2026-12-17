import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import type {CharacterDesign, SceneSpec} from '../scene_engine/types';
import {SceneBuilder} from '../scene_engine/SceneBuilder';

export const Cinematic3D: React.FC<{
  scene: SceneSpec;
  characters: CharacterDesign[];
  width: number;
  height: number;
  t: number;
  progress: number;
}> = ({scene, characters, width, height, t, progress}) => {
  const skyTop = scene.environment?.skyTop ?? '#0f172a';
  const skyBottom = scene.environment?.skyBottom ?? '#334155';
  return (
    <div style={{width, height, background: `linear-gradient(180deg, ${skyTop} 0%, ${skyBottom} 100%)`}}>
      <ThreeCanvas width={width} height={height} shadows camera={{fov: scene.camera?.fov ?? 45, position: [0, 3, 12]}}>
        <SceneBuilder scene={scene} characters={characters} t={t} progress={progress} />
      </ThreeCanvas>
    </div>
  );
};
