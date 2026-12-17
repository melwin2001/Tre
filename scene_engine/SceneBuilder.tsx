import React from 'react';
import type {CharacterDesign, SceneSpec} from './types';
import {CameraRig} from './CameraRig';
import {LightingBuilder} from './LightingBuilder';
import {EnvironmentBuilder} from './EnvironmentBuilder';
import {GeometryBuilder} from './GeometryBuilder';
import {CharacterBuilder} from './CharacterBuilder';

export const SceneBuilder: React.FC<{
  scene: SceneSpec;
  characters: CharacterDesign[];
  t: number;
  progress: number;
}> = ({scene, characters, t, progress}) => {
  return (
    <>
      <CameraRig camera={scene.camera} progress={progress} />
      <LightingBuilder lighting={scene.lighting} />
      <EnvironmentBuilder env={scene.environment} t={t} />
      <GeometryBuilder objects={scene.objects ?? []} t={t} />
      <CharacterBuilder placements={scene.characters ?? []} designs={characters} t={t} />
    </>
  );
};
