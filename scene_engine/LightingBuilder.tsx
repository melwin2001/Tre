import React from 'react';
import type {LightingSpec} from './types';

export const LightingBuilder: React.FC<{lighting?: LightingSpec}> = ({lighting}) => {
  const ambientColor = lighting?.ambientColor ?? '#dbeafe';
  const ambientIntensity = lighting?.ambientIntensity ?? 0.9;
  const sunColor = lighting?.sunColor ?? '#fff7ed';
  const sunIntensity = lighting?.sunIntensity ?? 2.0;
  const sunPosition = lighting?.sunPosition ?? [8, 12, 10];

  return (
    <>
      <ambientLight color={ambientColor} intensity={ambientIntensity} />
      <directionalLight
        color={sunColor}
        intensity={sunIntensity}
        position={sunPosition}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
      />
      {lighting?.accentColor && (
        <pointLight
          color={lighting.accentColor}
          position={lighting.accentPosition ?? [-4, 4, 4]}
          intensity={lighting.accentIntensity ?? 1.8}
          distance={20}
        />
      )}
    </>
  );
};
