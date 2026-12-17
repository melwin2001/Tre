import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import rawStory from '../story.json';
import type {StoryPlan} from '../scene_engine/types';
import {Cinematic3D} from '../renderers/Cinematic3D';
import {CharacterScene} from '../renderers/CharacterScene';
import {EnvironmentScene} from '../renderers/EnvironmentScene';
import {InfographicScene} from '../renderers/InfographicScene';
import {MapScene} from '../renderers/MapScene';
import {TimelineScene} from '../renderers/TimelineScene';

const story = rawStory as unknown as StoryPlan;

export const Short: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps, durationInFrames} = useVideoConfig();

  // Compute scene index from per-scene durationSeconds
  let cursor = 0;
  let activeScene = story.scenes[story.scenes.length - 1];
  let localFrame = 0;
  let sceneFrames = Math.max(1, Math.round(activeScene.durationSeconds * fps));

  for (const s of story.scenes) {
    const len = Math.max(1, Math.round(s.durationSeconds * fps));
    if (frame < cursor + len) {
      activeScene = s;
      localFrame = frame - cursor;
      sceneFrames = len;
      break;
    }
    cursor += len;
  }

  const progress = Math.min(1, localFrame / Math.max(1, sceneFrames - 1));
  const t = localFrame / fps;
  const characters = story.characters ?? [];
  const renderer = activeScene.renderer ?? 'Cinematic3D';
  const caption = activeScene.caption ?? activeScene.narration ?? '';

  return (
    <AbsoluteFill>
      {renderer === 'InfographicScene' ? (
        <InfographicScene scene={activeScene} width={width} height={height} progress={progress} />
      ) : renderer === 'TimelineScene' ? (
        <TimelineScene scene={activeScene} width={width} height={height} progress={progress} />
      ) : renderer === 'CharacterScene' ? (
        <CharacterScene scene={activeScene} characters={characters} width={width} height={height} t={t} progress={progress} />
      ) : renderer === 'EnvironmentScene' ? (
        <EnvironmentScene scene={activeScene} characters={characters} width={width} height={height} t={t} progress={progress} />
      ) : renderer === 'MapScene' ? (
        <MapScene scene={activeScene} characters={characters} width={width} height={height} t={t} progress={progress} />
      ) : (
        <Cinematic3D scene={activeScene} characters={characters} width={width} height={height} t={t} progress={progress} />
      )}

      {/* Cinematic caption overlay */}
      {caption && (
        <div
          style={{
            position: 'absolute',
            bottom: 180,
            left: 80,
            right: 80,
            textAlign: 'center',
            fontFamily: 'sans-serif',
            fontWeight: 900,
            fontSize: 54,
            lineHeight: 1.2,
            color: '#ffffff',
            textShadow: '0 4px 20px rgba(0,0,0,0.85)',
          }}
        >
          {caption}
        </div>
      )}

      {/* Progress bar */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          height: 10,
          width: `${((frame + 1) / Math.max(1, durationInFrames)) * 100}%`,
          background: '#fbbf24',
        }}
      />

      {/* Subtle scene fade transition */}
      <AbsoluteFill
        style={{
          background: '#000000',
          opacity: Math.max(0, 1 - localFrame / 8) * 0.45,
          pointerEvents: 'none',
        }}
      />
    </AbsoluteFill>
  );
};
