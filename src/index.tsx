import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Short} from './Short';
import rawStory from '../story.json';
import type {StoryPlan} from '../scene_engine/types';

const story = rawStory as unknown as StoryPlan;
const FPS = 30;
const totalFrames = Math.max(
  FPS,
  story.scenes.reduce((acc, s) => acc + Math.max(1, Math.round((s.durationSeconds || 3) * FPS)), 0),
);

const Root: React.FC = () => (
  <Composition id="Viral" component={Short} durationInFrames={totalFrames} fps={FPS} width={1080} height={1920} />
);

registerRoot(Root);
