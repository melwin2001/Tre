import React from 'react';
import type {CharacterDesign, CharacterPlacement} from './types';
import {PrimitivePart} from './PrimitivePart';

export const CharacterBuilder: React.FC<{
  placements: CharacterPlacement[];
  designs: CharacterDesign[];
  t: number;
}> = ({placements, designs, t}) => {
  const byId = new Map(designs.map((d) => [d.id, d]));

  return (
    <>
      {placements.map((pl, idx) => {
        const d = byId.get(pl.id);
        const h = d?.proportions?.height ?? 1;
        const b = d?.proportions?.build ?? 1;
        const action = (pl.action ?? 'stand').toLowerCase();
        const isWalk = action === 'walk' || action === 'run';
        const speed = action === 'run' ? 10 : 5;
        const bounceY =
          action === 'jump'
            ? Math.abs(Math.sin(t * 5 + idx)) * 0.7
            : isWalk
              ? Math.abs(Math.sin(t * speed + idx)) * 0.14
              : action === 'sit'
                ? -0.25
                : 0;
        const bodyTiltZ = isWalk ? Math.sin(t * speed + idx) * 0.06 : 0;

        // If the LLM designed custom 3D parts (fox, robot, bird, doctor, etc.), render them directly
        if (d?.parts && d.parts.length > 0) {
          return (
            <group
              key={`${pl.id}-${idx}`}
              position={[pl.position[0], pl.position[1] + bounceY, pl.position[2]]}
              rotation={[0, pl.rotationY ?? 0, bodyTiltZ]}
              scale={[b, h, b]}
            >
              {d.parts.map((part, pi) => (
                <PrimitivePart key={`${part.name ?? part.shape}-${pi}`} part={part} seed={idx * 50 + pi} t={t} />
              ))}
            </group>
          );
        }

        // Fallback stylized humanoid when no custom parts are supplied
        const primary = d?.palette?.primary ?? '#3b82f6';
        const secondary = d?.palette?.secondary ?? '#1e293b';
        const skin = d?.skinTone ?? '#f1c29a';
        const hair = d?.hairColor ?? '#2b1b11';
        const legSwing = isWalk ? Math.sin(t * speed + idx) * (action === 'run' ? 0.65 : 0.35) : 0;
        const armSwing =
          action === 'wave' || action === 'cheer'
            ? 2.2 + Math.sin(t * 7 + idx) * 0.25
            : action === 'point'
              ? 1.4
              : isWalk
                ? -legSwing
                : 0.15;

        return (
          <group
            key={`${pl.id}-${idx}`}
            position={[pl.position[0], pl.position[1] + bounceY, pl.position[2]]}
            rotation={[0, pl.rotationY ?? 0, 0]}
            scale={[b, h, b]}
          >
            <mesh position={[0, 1.05, 0]} castShadow>
              <boxGeometry args={[0.52, 0.76, 0.3]} />
              <meshStandardMaterial color={primary} roughness={0.7} />
            </mesh>
            <mesh position={[0, 1.7, 0]} castShadow>
              <sphereGeometry args={[0.26, 20, 20]} />
              <meshStandardMaterial color={skin} roughness={0.6} />
            </mesh>
            <mesh position={[0, 1.82, -0.04]} castShadow>
              <sphereGeometry args={[0.26, 16, 16, 0, Math.PI * 2, 0, Math.PI * 0.6]} />
              <meshStandardMaterial color={hair} roughness={0.85} />
            </mesh>
            {[-0.08, 0.08].map((dx) => (
              <mesh key={dx} position={[dx, 1.72, 0.24]}>
                <sphereGeometry args={[0.032, 8, 8]} />
                <meshBasicMaterial color="#111111" />
              </mesh>
            ))}
            {[-1, 1].map((side) => (
              <group key={side} position={[side * 0.34, 1.35, 0]} rotation={[0, 0, side * armSwing]}>
                <mesh position={[0, -0.28, 0]} castShadow>
                  <capsuleGeometry args={[0.075, 0.42, 4, 8]} />
                  <meshStandardMaterial color={primary} />
                </mesh>
              </group>
            ))}
            {[-1, 1].map((side) => (
              <group key={side} position={[side * 0.14, 0.65, 0]} rotation={[side * legSwing, 0, 0]}>
                <mesh position={[0, -0.32, 0]} castShadow>
                  <capsuleGeometry args={[0.085, 0.45, 4, 8]} />
                  <meshStandardMaterial color={secondary} />
                </mesh>
              </group>
            ))}
          </group>
        );
      })}
    </>
  );
};
