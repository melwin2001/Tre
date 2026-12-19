import * as THREE from 'three';
import type {LightDef, SceneDef} from './types';
import {DEG, finite, safeColor, v3, clamp} from './util';
import {compileExpr} from './expr';

export interface LightRuntime {group: THREE.Group; update: (t: number, p: number) => void; flash: THREE.HemisphereLight}

// Builds the lights of a scene. If the model gave none, a sensible sun/sky rig is derived from the sky definition.
export function buildLights(scene: SceneDef, extent: number): LightRuntime {
  const group = new THREE.Group(); const dyn: {l: THREE.Light; base: number; fn: ReturnType<typeof compileExpr>}[] = [];
  let defs: LightDef[] = scene.lights && scene.lights.length ? scene.lights : [];
  if (!defs.length) {
    const sun = scene.sky?.sun; const az = (sun?.azimuth ?? 40) * DEG, el = (sun?.elevation ?? 45) * DEG;
    const night = !sun || sun.elevation < 2;
    const skyFill = '#' + safeColor(scene.sky?.top, '#9ec5ff').lerp(safeColor(scene.sky?.bottom, '#ffffff'), 0.55).getHexString();
    defs = [
      {type: 'hemisphere', color: skyFill, ground_color: '#6a5f4a', intensity: night ? 0.5 : 2.2},
      {type: 'directional', color: sun?.color || (night ? '#8fa4ff' : '#fff2d6'), intensity: sun?.intensity ?? (night ? 0.7 : 2.4), cast_shadow: true,
        position: [Math.sin(az) * Math.cos(el) * 60, Math.sin(el) * 60 + 4, Math.cos(az) * Math.cos(el) * 60]},
    ];
  }
  for (const d of defs.slice(0, 16)) {
    const col = safeColor(d.color, '#ffffff'); const inten = finite(d.intensity, 1); let l: THREE.Light;
    const pos = v3(d.position, [10, 20, 10]);
    if (d.type === 'ambient') l = new THREE.AmbientLight(col, inten);
    else if (d.type === 'hemisphere') l = new THREE.HemisphereLight(col, safeColor(d.ground_color, '#444444'), inten);
    else if (d.type === 'point') { l = new THREE.PointLight(col, inten * 30, finite(d.distance, 30), 1.6); l.position.set(...pos); }
    else if (d.type === 'spot') {
      const s = new THREE.SpotLight(col, inten * 120, finite(d.distance, 60), clamp(finite(d.angle, 35), 5, 80) * DEG, 0.4, 1.4);
      s.position.set(...pos); s.target.position.set(...v3(d.target)); group.add(s.target); l = s;
      if (d.cast_shadow) { s.castShadow = true; s.shadow.mapSize.set(1024, 1024); }
    } else {
      const dl = new THREE.DirectionalLight(col, inten); dl.position.set(...pos); dl.target.position.set(...v3(d.target)); group.add(dl.target); l = dl;
      if (d.cast_shadow !== false) {
        dl.castShadow = true; dl.shadow.mapSize.set(2048, 2048); const e = clamp(extent, 20, 120) * 0.6;
        Object.assign(dl.shadow.camera, {left: -e, right: e, top: e, bottom: -e, near: 1, far: 260}); dl.shadow.bias = -0.0004; dl.shadow.normalBias = 0.05;
      }
    }
    group.add(l);
    if (d.intensity_expr) dyn.push({l, base: inten, fn: compileExpr(d.intensity_expr)});
  }
  const flash = new THREE.HemisphereLight('#cfd8ff', '#ffffff', 0); group.add(flash);
  return {group, flash, update: (t, p) => { for (const d of dyn) { const v = d.fn ? d.fn({t, p, i: 0, n: 1}) : 1; (d.l as any).intensity = d.base * (isFinite(v) ? v : 1) * (d.l.type === 'PointLight' ? 30 : d.l.type === 'SpotLight' ? 120 : 1); } }};
}
