import * as THREE from 'three';
import {compileExpr} from './expr';
import {DEG, finite} from './util';

export interface Animator {
  obj: THREE.Object3D; pos: THREE.Vector3; rot: THREE.Vector3; scl: THREE.Vector3;
  exprs: {prop: string; fn: NonNullable<ReturnType<typeof compileExpr>>}[]; i: number; n: number;
}

// Registers per-frame animation expressions for an object. Expressions are evaluated deterministically from time.
export function makeAnimator(obj: THREE.Object3D, anim: Record<string, string> | undefined, i = 0, n = 1): Animator | null {
  if (!anim) return null;
  const exprs: Animator['exprs'] = [];
  for (const [prop, src] of Object.entries(anim)) {
    if (!/^(position|rotation|scale)(\.[xyz])?$|^visible$/.test(prop)) continue;
    const fn = compileExpr(String(src)); if (fn) exprs.push({prop, fn});
  }
  if (!exprs.length) return null;
  return {obj, pos: obj.position.clone(), rot: new THREE.Vector3(obj.rotation.x, obj.rotation.y, obj.rotation.z), scl: obj.scale.clone(), exprs, i, n};
}

export function applyAnimators(list: Animator[], t: number, p: number) {
  for (const a of list) {
    const vars = {t, p, i: a.i, n: a.n};
    a.obj.position.copy(a.pos); a.obj.rotation.set(a.rot.x, a.rot.y, a.rot.z); a.obj.scale.copy(a.scl);
    for (const {prop, fn} of a.exprs) {
      const raw = fn(vars); const val = isFinite(raw) ? raw : 0;
      const [k, ax] = prop.split('.');
      if (k === 'visible') { a.obj.visible = val > 0.5; continue; }
      const axes = ax ? [ax] : ['x', 'y', 'z'];
      for (const x of axes) {
        if (k === 'position') (a.obj.position as any)[x] += val;
        else if (k === 'rotation') (a.obj.rotation as any)[x] += val * DEG;
        else if (k === 'scale') (a.obj.scale as any)[x] *= finite(val, 1);
      }
    }
  }
}
