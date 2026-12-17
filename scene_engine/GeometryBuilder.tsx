import {PrimitivePart} from './PrimitivePart';
import React from 'react';
import type {SceneObjectSpec, Vec3} from './types';
import {computeAnimatedTransform} from './AnimationEngine';

function pseudoRand(seed: number): number {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}

const SingleObject: React.FC<{spec: SceneObjectSpec; position: Vec3; seed: number; t: number}> = ({
  spec,
  position,
  seed,
  t,
}) => {
  const baseRot: Vec3 = spec.rotation ?? [0, 0, 0];
  const baseScale: Vec3 = spec.scale ?? [1, 1, 1];
  const {position: p, rotation: r, scale: s} = computeAnimatedTransform(
    position,
    baseRot,
    baseScale,
    spec.animation,
    t,
    seed,
  );
  const color = spec.color ?? '#8b9bb4';
  const mat = {
    color,
    roughness: spec.material?.roughness ?? 0.65,
    metalness: spec.material?.metalness ?? 0.1,
    emissive: spec.material?.emissive ?? '#000000',
    emissiveIntensity: spec.material?.emissiveIntensity ?? 0,
    opacity: spec.material?.opacity ?? 1,
    transparent: spec.material?.transparent ?? false,
    wireframe: spec.material?.wireframe ?? false,
  };

  switch (spec.type) {
    case 'composite':
      return (
        <group position={p} rotation={r} scale={s}>
          {(spec.parts ?? []).map((part, pi) => (
            <PrimitivePart key={`${part.name ?? part.shape}-${pi}`} part={part} seed={seed * 31 + pi} t={t} />
          ))}
        </group>
      );
    case 'capsule':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <capsuleGeometry args={[0.3, 0.7, 6, 12]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
    case 'tree':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 0.8, 0]} castShadow>
            <cylinderGeometry args={[0.12, 0.18, 1.6, 8]} />
            <meshStandardMaterial color="#5b3d28" roughness={0.9} />
          </mesh>
          <mesh position={[0, 2.0, 0]} castShadow>
            <coneGeometry args={[0.85, 1.8, 8]} />
            <meshStandardMaterial color={spec.color ?? '#2f6d3a'} roughness={0.8} />
          </mesh>
          <mesh position={[0, 2.8, 0]} castShadow>
            <coneGeometry args={[0.62, 1.4, 8]} />
            <meshStandardMaterial color={spec.color ?? '#3b8447'} roughness={0.8} />
          </mesh>
        </group>
      );
    case 'mountain':
      return (
        <mesh position={p} rotation={r} scale={s} receiveShadow castShadow>
          <coneGeometry args={[3.5, 6.0, 7]} />
          <meshStandardMaterial {...mat} flatShading />
        </mesh>
      );
    case 'cabin':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 1.0, 0]} castShadow receiveShadow>
            <boxGeometry args={[3.2, 2.0, 2.6]} />
            <meshStandardMaterial color={spec.color ?? '#7c5335'} roughness={0.85} />
          </mesh>
          <mesh position={[0, 2.5, 0]} rotation={[0, Math.PI / 4, 0]} castShadow>
            <coneGeometry args={[2.7, 1.4, 4]} />
            <meshStandardMaterial color="#422a1b" roughness={0.9} />
          </mesh>
          <mesh position={[0, 0.7, 1.32]}>
            <boxGeometry args={[0.7, 1.4, 0.08]} />
            <meshStandardMaterial color="#2b1b11" />
          </mesh>
          <mesh position={[0.95, 1.15, 1.32]}>
            <boxGeometry args={[0.55, 0.55, 0.08]} />
            <meshStandardMaterial color="#ffd27d" emissive="#ffb347" emissiveIntensity={1.4} />
          </mesh>
        </group>
      );
    case 'campfire':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 0.12, 0]} rotation={[0.1, 0.4, Math.PI / 2]}>
            <cylinderGeometry args={[0.08, 0.08, 1.0, 6]} />
            <meshStandardMaterial color="#4a2e1b" />
          </mesh>
          <mesh position={[0, 0.12, 0]} rotation={[-0.1, -0.5, Math.PI / 2]}>
            <cylinderGeometry args={[0.08, 0.08, 1.0, 6]} />
            <meshStandardMaterial color="#3d2415" />
          </mesh>
          <mesh position={[0, 0.45 + Math.sin(t * 14) * 0.06, 0]} scale={[1, 1 + Math.sin(t * 18) * 0.18, 1]}>
            <coneGeometry args={[0.28, 0.75, 7]} />
            <meshStandardMaterial color="#ff7b00" emissive="#ff5500" emissiveIntensity={2.5} transparent opacity={0.9} />
          </mesh>
          <pointLight position={[0, 0.8, 0]} color="#ff9d42" intensity={3.5} distance={10} />
        </group>
      );
    case 'building':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 2, 0]} castShadow receiveShadow>
            <boxGeometry args={[1.8, 4, 1.8]} />
            <meshStandardMaterial {...mat} />
          </mesh>
          <mesh position={[0, 2.2, 0.92]}>
            <boxGeometry args={[1.4, 2.8, 0.04]} />
            <meshStandardMaterial color="#ffd98a" emissive="#ffbd59" emissiveIntensity={0.6} />
          </mesh>
        </group>
      );
    case 'lantern':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh>
            <sphereGeometry args={[0.22, 16, 16]} />
            <meshStandardMaterial color="#ffe49e" emissive="#ffba42" emissiveIntensity={2.2} />
          </mesh>
          <pointLight color="#ffbe55" intensity={2} distance={8} />
        </group>
      );
    case 'water':
      return (
        <mesh position={p} rotation={[-Math.PI / 2, 0, 0]} scale={s} receiveShadow>
          <planeGeometry args={[10, 10, 8, 8]} />
          <meshStandardMaterial color={spec.color ?? '#2274a5'} roughness={0.15} metalness={0.4} transparent opacity={0.85} />
        </mesh>
      );
    case 'cloud':
      return (
        <group position={p} rotation={r} scale={s}>
          {[-0.8, 0, 0.8].map((dx, i) => (
            <mesh key={i} position={[dx, i === 1 ? 0.25 : 0, 0]}>
              <sphereGeometry args={[i === 1 ? 0.75 : 0.55, 16, 16]} />
              <meshStandardMaterial color={spec.color ?? '#f1f5f9'} roughness={0.95} />
            </mesh>
          ))}
        </group>
      );
    case 'table':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 0.8, 0]} castShadow><boxGeometry args={[1.6, 0.12, 0.9]} /><meshStandardMaterial color={spec.color ?? '#6d4c3d'} /></mesh>
          {[-0.65, 0.65].flatMap((x) => [-0.35, 0.35].map((z) => (
            <mesh key={`${x}-${z}`} position={[x, 0.4, z]} castShadow><boxGeometry args={[0.1, 0.8, 0.1]} /><meshStandardMaterial color="#4a3328" /></mesh>
          )))}
        </group>
      );
    case 'chair':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 0.45, 0]}><boxGeometry args={[0.5, 0.08, 0.5]} /><meshStandardMaterial color={spec.color ?? '#6d4c3d'} /></mesh>
          <mesh position={[0, 0.8, -0.22]}><boxGeometry args={[0.5, 0.65, 0.08]} /><meshStandardMaterial color={spec.color ?? '#6d4c3d'} /></mesh>
        </group>
      );
    case 'bridge':
      return (
        <group position={p} rotation={r} scale={s}>
          <mesh position={[0, 0.25, 0]} receiveShadow><boxGeometry args={[4.5, 0.2, 1.4]} /><meshStandardMaterial color={spec.color ?? '#7f5539'} /></mesh>
          <mesh position={[0, 0.75, 0.65]}><boxGeometry args={[4.5, 0.1, 0.1]} /><meshStandardMaterial color="#5c3d2e" /></mesh>
          <mesh position={[0, 0.75, -0.65]}><boxGeometry args={[4.5, 0.1, 0.1]} /><meshStandardMaterial color="#5c3d2e" /></mesh>
        </group>
      );
    case 'rock':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <dodecahedronGeometry args={[0.55, 0]} />
          <meshStandardMaterial {...mat} flatShading />
        </mesh>
      );
    case 'sphere':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <sphereGeometry args={[0.6, 24, 24]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
    case 'cylinder':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <cylinderGeometry args={[0.45, 0.45, 1.4, 20]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
    case 'cone':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <coneGeometry args={[0.6, 1.4, 20]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
    case 'torus':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <torusGeometry args={[0.7, 0.2, 16, 32]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
    case 'octahedron':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow>
          <octahedronGeometry args={[0.65, 0]} />
          <meshStandardMaterial {...mat} flatShading />
        </mesh>
      );
    case 'icosahedron':
      return (
        <mesh position={p} rotation={r} scale={s} castShadow>
          <icosahedronGeometry args={[0.65, 0]} />
          <meshStandardMaterial {...mat} flatShading />
        </mesh>
      );
    case 'plane':
      return (
        <mesh position={p} rotation={r} scale={s} receiveShadow>
          <planeGeometry args={[2, 2]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
    default:
      return (
        <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
          <boxGeometry args={[1, 1, 1]} />
          <meshStandardMaterial {...mat} />
        </mesh>
      );
  }
};

export const GeometryBuilder: React.FC<{objects: SceneObjectSpec[]; t: number}> = ({objects, t}) => {
  return (
    <>
      {objects.map((spec, idx) => {
        const count = Math.max(1, Math.min(120, spec.count ?? 1));
        const spread = spec.spread ?? [0, 0, 0];
        if (count === 1) {
          return <SingleObject key={`${spec.name ?? spec.type}-${idx}`} spec={spec} position={spec.position} seed={idx} t={t} />;
        }
        return (
          <group key={`${spec.name ?? spec.type}-${idx}`}>
            {Array.from({length: count}, (_, i) => {
              const s = idx * 100 + i + 1;
              const px = spec.position[0] + (pseudoRand(s) - 0.5) * spread[0];
              const py = spec.position[1] + (pseudoRand(s + 13) - 0.5) * spread[1];
              const pz = spec.position[2] + (pseudoRand(s + 29) - 0.5) * spread[2];
              return <SingleObject key={i} spec={spec} position={[px, py, pz]} seed={s} t={t} />;
            })}
          </group>
        );
      })}
    </>
  );
};
