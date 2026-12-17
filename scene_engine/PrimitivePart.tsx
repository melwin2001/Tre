import React from 'react';
import type {PartSpec, Vec3} from './types';
import {computeAnimatedTransform} from './AnimationEngine';

export const PrimitivePart: React.FC<{part: PartSpec; seed: number; t: number}> = ({part, seed, t}) => {
  const baseRot: Vec3 = part.rotation ?? [0, 0, 0];
  const baseScale: Vec3 = part.scale ?? [1, 1, 1];
  const {position: p, rotation: r, scale: s} = computeAnimatedTransform(
    part.position,
    baseRot,
    baseScale,
    part.animation,
    t,
    seed,
  );
  const mat = {
    color: part.color ?? '#cbd5e1',
    roughness: part.material?.roughness ?? 0.65,
    metalness: part.material?.metalness ?? 0.1,
    emissive: part.material?.emissive ?? '#000000',
    emissiveIntensity: part.material?.emissiveIntensity ?? 0,
    opacity: part.material?.opacity ?? 1,
    transparent: part.material?.transparent ?? false,
    wireframe: part.material?.wireframe ?? false,
  };

  const geom = (() => {
    switch (part.shape) {
      case 'sphere':
        return <sphereGeometry args={[0.5, 20, 20]} />;
      case 'cylinder':
        return <cylinderGeometry args={[0.5, 0.5, 1, 18]} />;
      case 'cone':
        return <coneGeometry args={[0.5, 1, 16]} />;
      case 'torus':
        return <torusGeometry args={[0.5, 0.18, 12, 24]} />;
      case 'capsule':
        return <capsuleGeometry args={[0.25, 0.5, 6, 12]} />;
      case 'plane':
        return <planeGeometry args={[1, 1]} />;
      case 'octahedron':
        return <octahedronGeometry args={[0.5, 0]} />;
      case 'icosahedron':
        return <icosahedronGeometry args={[0.5, 0]} />;
      default:
        return <boxGeometry args={[1, 1, 1]} />;
    }
  })();

  return (
    <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
      {geom}
      <meshStandardMaterial {...mat} />
    </mesh>
  );
};
