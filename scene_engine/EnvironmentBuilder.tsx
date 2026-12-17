import React from 'react';
import type {EnvironmentSpec} from './types';

function hash(n: number): number {
  const x = Math.sin(n * 91.3458) * 47453.5453;
  return x - Math.floor(x);
}

export const EnvironmentBuilder: React.FC<{env?: EnvironmentSpec; t: number}> = ({env, t}) => {
  const groundColor = env?.groundColor ?? '#3b5249';
  const fogColor = env?.fogColor ?? env?.skyBottom ?? '#cbd5e1';
  const effects = env?.effects ?? [];

  return (
    <>
      <fog attach="fog" args={[fogColor, env?.fogNear ?? 14, env?.fogFar ?? 55]} />
      <mesh position={[0, -0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[120, 120]} />
        <meshStandardMaterial color={groundColor} roughness={0.95} />
      </mesh>

      {effects.includes('stars') && (
        <group>
          {Array.from({length: 90}, (_, i) => (
            <mesh
              key={i}
              position={[(hash(i) - 0.5) * 60, 4 + hash(i + 101) * 28, -22 - hash(i + 202) * 18]}
            >
              <sphereGeometry args={[0.04 + (i % 3) * 0.02, 6, 6]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
          ))}
        </group>
      )}

      {effects.includes('rain') && (
        <group>
          {Array.from({length: 80}, (_, i) => {
            const x = (hash(i) - 0.5) * 24;
            const y = ((12 - (t * 14 + i * 0.9) % 14) + 14) % 14;
            const z = (hash(i + 55) - 0.5) * 18;
            return (
              <mesh key={i} position={[x, y, z]} rotation={[0, 0, 0.12]}>
                <boxGeometry args={[0.02, 0.55, 0.02]} />
                <meshBasicMaterial color="#a5d8ff" transparent opacity={0.65} />
              </mesh>
            );
          })}
        </group>
      )}

      {effects.includes('snow') && (
        <group>
          {Array.from({length: 60}, (_, i) => {
            const x = (hash(i) - 0.5) * 24 + Math.sin(t + i) * 0.3;
            const y = ((12 - (t * 2.2 + i * 1.1) % 13) + 13) % 13;
            const z = (hash(i + 77) - 0.5) * 18;
            return (
              <mesh key={i} position={[x, y, z]}>
                <sphereGeometry args={[0.06, 6, 6]} />
                <meshBasicMaterial color="#ffffff" />
              </mesh>
            );
          })}
        </group>
      )}

      {effects.includes('dust') && (
        <group>
          {Array.from({length: 40}, (_, i) => {
            const x = (hash(i) - 0.5) * 18 + Math.sin(t * 0.5 + i) * 0.5;
            const y = 0.5 + hash(i + 19) * 6 + Math.cos(t * 0.4 + i) * 0.2;
            const z = (hash(i + 37) - 0.5) * 14;
            return (
              <mesh key={i} position={[x, y, z]}>
                <sphereGeometry args={[0.035, 6, 6]} />
                <meshBasicMaterial color="#fde68a" transparent opacity={0.55} />
              </mesh>
            );
          })}
        </group>
      )}
    </>
  );
};
