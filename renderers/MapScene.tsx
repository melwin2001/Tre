import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import type {CharacterDesign, SceneSpec} from '../scene_engine/types';
import {SceneBuilder} from '../scene_engine/SceneBuilder';

export const MapScene: React.FC<{
  scene: SceneSpec;
  characters: CharacterDesign[];
  width: number;
  height: number;
  t: number;
  progress: number;
}> = ({scene, characters, width, height, t, progress}) => {
  const skyTop = scene.environment?.skyTop ?? '#0b132b';
  const skyBottom = scene.environment?.skyBottom ?? '#1c2541';
  const markers = scene.mapMarkers ?? [];

  return (
    <div style={{width, height, background: `linear-gradient(180deg, ${skyTop} 0%, ${skyBottom} 100%)`}}>
      <ThreeCanvas width={width} height={height} shadows camera={{fov: scene.camera?.fov ?? 45, position: [0, 10, 14]}}>
        <SceneBuilder scene={scene} characters={characters} t={t} progress={progress} />
        {markers.map((m, i) => {
          const pulse = 1 + Math.sin(t * 5 + i) * 0.15;
          return (
            <group key={i} position={[m.x, 0.4, m.z]}>
              <mesh position={[0, 0.7, 0]} scale={[pulse, pulse, pulse]}>
                <coneGeometry args={[0.28, 0.9, 12]} />
                <meshStandardMaterial
                  color={m.highlight ? '#ef4444' : '#38bdf8'}
                  emissive={m.highlight ? '#dc2626' : '#0284c7'}
                  emissiveIntensity={1.2}
                />
              </mesh>
              <mesh position={[0, 0.05, 0]} rotation={[-Math.PI / 2, 0, 0]}>
                <ringGeometry args={[0.35, 0.55, 24]} />
                <meshBasicMaterial color={m.highlight ? '#fca5a5' : '#7dd3fc'} transparent opacity={0.75} />
              </mesh>
            </group>
          );
        })}
      </ThreeCanvas>
    </div>
  );
};
