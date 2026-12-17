import type {AnimationSpec, Vec3} from './types';

export function computeAnimatedTransform(
  basePos: Vec3,
  baseRot: Vec3,
  baseScale: Vec3,
  anim: AnimationSpec | undefined,
  t: number,
  seed: number,
): {position: Vec3; rotation: Vec3; scale: Vec3} {
  if (!anim || !anim.kind) {
    return {position: basePos, rotation: baseRot, scale: baseScale};
  }
  const speed = anim.speed ?? 1;
  const amp = anim.amplitude ?? 0.25;
  const phase = t * speed + seed * 1.7;

  if (anim.kind === 'spin') {
    return {
      position: basePos,
      rotation: [baseRot[0], baseRot[1] + phase, baseRot[2]],
      scale: baseScale,
    };
  }
  if (anim.kind === 'float') {
    return {
      position: [basePos[0], basePos[1] + Math.sin(phase) * amp, basePos[2]],
      rotation: baseRot,
      scale: baseScale,
    };
  }
  if (anim.kind === 'sway') {
    return {
      position: basePos,
      rotation: [baseRot[0], baseRot[1], baseRot[2] + Math.sin(phase) * amp * 0.3],
      scale: baseScale,
    };
  }
  if (anim.kind === 'pulse' || anim.kind === 'flicker') {
    const f = 1 + Math.sin(phase * (anim.kind === 'flicker' ? 5 : 1)) * amp * 0.25;
    return {
      position: basePos,
      rotation: baseRot,
      scale: [baseScale[0] * f, baseScale[1] * f, baseScale[2] * f],
    };
  }
  return {position: basePos, rotation: baseRot, scale: baseScale};
}
