import type {SceneDef, ShotDef, V3} from './types';
import {DEG, clamp, ease, finite, mix, mixV, noise2, v3} from './util';

export interface CamState {pos: V3; look: V3; fov: number; shot: number}

export function computeCamera(scene: SceneDef, t: number, target: (id: string) => V3 | null): CamState {
  const shots: ShotDef[] = scene.camera?.shots?.length ? scene.camera.shots : [{start: 0, end: scene.duration, from: [0, 3, 12], look_at: [0, 1, 0]}];
  let idx = shots.findIndex((s) => t >= s.start && t < s.end); if (idx < 0) idx = t < shots[0].start ? 0 : shots.length - 1;
  const s = shots[idx]; const u = ease((t - s.start) / Math.max(0.001, s.end - s.start), s.ease || 'inout');
  let pos: V3;
  if (s.orbit) { const a = mix(s.orbit.start_deg, s.orbit.end_deg, u) * DEG, c = v3(s.orbit.center); pos = [c[0] + Math.cos(a) * s.orbit.radius, c[1] + s.orbit.height, c[2] + Math.sin(a) * s.orbit.radius]; }
  else pos = mixV(v3(s.from), s.to ? v3(s.to) : v3(s.from), u);
  let look: V3;
  const f = s.follow ? target(s.follow) : null;
  if (f) look = [f[0], f[1] + 1.2, f[2]];
  else if (s.orbit && !s.look_at) look = v3(s.orbit.center);
  else look = mixV(v3(s.look_at, [0, 1, 0]), s.look_at_to ? v3(s.look_at_to) : v3(s.look_at, [0, 1, 0]), u);
  const sh = clamp(finite(s.shake, 0), 0, 1) * 0.08;
  if (sh) { for (let k = 0; k < 3; k++) { pos[k] += (noise2(t * 6, k * 7.1) - 0.5) * sh * 2; look[k] += (noise2(t * 5, k * 3.3 + 9) - 0.5) * sh; } }
  const fov = mix(finite(s.fov, scene.camera?.fov ?? 50), finite(s.fov_to, finite(s.fov, scene.camera?.fov ?? 50)), u);
  return {pos, look, fov, shot: idx};
}
