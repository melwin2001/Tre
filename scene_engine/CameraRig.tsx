import React from 'react';
import {useThree} from '@react-three/fiber';
import type {CameraSpec} from './types';

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

export const CameraRig: React.FC<{camera?: CameraSpec; progress: number}> = ({camera, progress}) => {
  const {camera: threeCam} = useThree();
  const start = camera?.startPosition ?? [0, 3.5, 13];
  const end = camera?.endPosition ?? [0, 3.0, 10];
  const lookAt = camera?.lookAt ?? [0, 1.4, 0];
  const movement = (camera?.movement ?? 'dolly').toLowerCase();

  let x = lerp(start[0], end[0], progress);
  let y = lerp(start[1], end[1], progress);
  let z = lerp(start[2], end[2], progress);

  if (movement === 'orbit') {
    const r = Math.hypot(start[0], start[2]) || 12;
    const angle = (progress - 0.5) * 1.1;
    x = Math.sin(angle) * r;
    z = Math.cos(angle) * r;
  }

  threeCam.position.set(x, y, z);
  threeCam.lookAt((lookAt[0] ?? 0), (lookAt[1] ?? 1.4), (lookAt[2] ?? 0));
  return null;
};
