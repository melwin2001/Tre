import React from 'react';
import {AbsoluteFill} from 'remotion';
import type {SceneDef, Story} from '../scene_engine/types';
import {Backdrop} from './common';

export const Cinematic3D: React.FC<{scene: SceneDef; story: Story}> = ({scene, story}) => (
  <AbsoluteFill>
    <Backdrop scene={scene} story={story} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}} />
  </AbsoluteFill>
);
