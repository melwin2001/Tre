import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {CharacterRef, SceneDef, Story, V3} from './types';
import {buildNode, newCtx} from './GeometryBuilder';
import {buildEffects, buildSky, buildTerrain} from './EnvironmentBuilder';
import {buildLights} from './LightingBuilder';
import {attachHolding, buildCharacter, LOCOMOTION} from './CharacterBuilder';
import {applyAnimators} from './AnimationEngine';
import {computeCamera} from './CameraRig';
import {disposeTree, finite, safeColor, v3} from './util';

// Camera clearance: instanced scatter (trees, rocks, crowds...) is placed procedurally, so a camera move can end up inside one.
// Instances closer to the camera than their own size (+margin) are hidden for that frame, like a crew clearing the set.
interface Clear {im: THREE.InstancedMesh; mats: Float32Array; pos: Float32Array; rad: Float32Array; hidden: Uint8Array}
function collectClearance(root: THREE.Object3D): Clear[] {
  root.updateMatrixWorld(true); const out: Clear[] = []; const m = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  root.traverse((o) => {
    const im = o as THREE.InstancedMesh; if (!im.isInstancedMesh || im.count === 0) return;
    im.geometry.computeBoundingSphere(); const r0 = im.geometry.boundingSphere?.radius ?? 0.5; const n = im.count;
    const c: Clear = {im, mats: new Float32Array(im.instanceMatrix.array as ArrayLike<number>), pos: new Float32Array(n * 3), rad: new Float32Array(n), hidden: new Uint8Array(n)};
    for (let i = 0; i < n; i++) { im.getMatrixAt(i, m); m.premultiply(im.matrixWorld); m.decompose(p, q, sc); c.pos.set([p.x, p.y, p.z], i * 3); c.rad[i] = r0 * Math.max(sc.x, sc.y, sc.z); }
    out.push(c);
  });
  return out;
}
function clearCamera(list: Clear[], cam: THREE.Vector3, margin = 1.2) {
  for (const c of list) {
    let dirty = false; const n = c.rad.length;
    for (let i = 0; i < n; i++) {
      const dx = c.pos[i * 3] - cam.x, dy = c.pos[i * 3 + 1] - cam.y, dz = c.pos[i * 3 + 2] - cam.z; const R = c.rad[i] + margin;
      const near = dx * dx + dy * dy + dz * dz < R * R;
      if (near !== !!c.hidden[i]) { c.hidden[i] = near ? 1 : 0; dirty = true; const a = c.im.instanceMatrix.array as Float32Array; if (near) a.fill(0, i * 16, i * 16 + 16); else a.set(c.mats.subarray(i * 16, i * 16 + 16), i * 16); }
    }
    if (dirty) c.im.instanceMatrix.needsUpdate = true;
  }
}

interface CharRT {def: CharacterRef; rig: ReturnType<typeof buildCharacter>; wrap: THREE.Group}

function build(scene: SceneDef, story: Story) {
  const terrain = scene.terrain ? buildTerrain(scene.terrain) : {group: new THREE.Group(), height: () => 0};
  const ctx = newCtx(story.prefabs || {}, terrain.height);
  const root = new THREE.Group(); root.add(terrain.group);
  const sky = buildSky(scene.sky); root.add(sky.group);
  const extent = scene.terrain ? Math.max(...(scene.terrain.size || [60, 60])) : 60;
  const lights = buildLights(scene, extent); root.add(lights.group);
  const fx = buildEffects(scene.effects, terrain.height); root.add(fx.group);
  for (const o of scene.objects || []) { const n = buildNode(o, ctx); if (n) root.add(n); }
  const chars: CharRT[] = [];
  for (const c of scene.characters || []) {
    const def = story.characters.find((x) => x.id === c.ref);
    if (!def) { ctx.warnings.push(`unknown character ${c.ref}`); continue; }
    const rig = buildCharacter(def, c.variant); const wrap = new THREE.Group(); wrap.add(rig.root);
    wrap.scale.setScalar(finite(c.scale, 1)); attachHolding(rig, c.holding, ctx); root.add(wrap); chars.push({def: c, rig, wrap});
  }
  console.log(`[scene ${scene.id}] nodes=${ctx.stats.nodes} instances=${ctx.stats.instances} chars=${chars.length} refused=${ctx.stats.refused} warnings=${ctx.warnings.length}`);
  ctx.warnings.slice(0, 20).forEach((w) => console.warn(`[scene ${scene.id}] ${w}`));
  return {root, ctx, terrain, sky, lights, fx, chars, clearance: collectClearance(root)};
}

function pathState(c: CharacterRef, t: number, h: (x: number, z: number) => number, hasTerrain: boolean) {
  const start: V3 = v3(c.position); const pts: [number, number][] = [[start[0], start[2]], ...(c.path || []).map((p) => (p.length >= 3 ? [p[0], p[2]] : [p[0], p[1]]) as [number, number])];
  const speed = finite(c.speed, c.action === 'run' ? 3.6 : 1.4); let dist = speed * t, x = pts[0][0], z = pts[0][1], face = (finite(c.rotation_y, 0) * Math.PI) / 180, moving = false;
  for (let i = 0; i < pts.length - 1; i++) {
    const dx = pts[i + 1][0] - pts[i][0], dz = pts[i + 1][1] - pts[i][1], L = Math.hypot(dx, dz); if (L < 1e-4) continue;
    face = Math.atan2(dx, dz);
    if (dist <= L) { x = pts[i][0] + (dx / L) * dist; z = pts[i][1] + (dz / L) * dist; moving = true; dist = -1; break; }
    dist -= L; x = pts[i + 1][0]; z = pts[i + 1][1];
  }
  const y = (c.on_terrain ?? hasTerrain) ? h(x, z) + start[1] : start[1];
  return {pos: [x, y, z] as V3, face, moving, speed};
}

export const SceneBuilder: React.FC<{scene: SceneDef; story: Story}> = ({scene, story}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const {gl, scene: three, camera, size} = useThree();
  const world = useMemo(() => build(scene, story), [scene.id]);
  useLayoutEffect(() => () => { three.remove(world.root); disposeTree(world.root); }, [world]);

  useLayoutEffect(() => {
    const t = frame / fps; const p = Math.min(1, t / Math.max(0.01, scene.duration));
    if (world.root.parent !== three) three.add(world.root);
    three.background = scene.sky ? null : safeColor(scene.background, '#101018');
    const f = scene.fog; three.fog = f ? (f.density ? new THREE.FogExp2(safeColor(f.color), f.density) : new THREE.Fog(safeColor(f.color), finite(f.near, 10), finite(f.far, 120))) : null;
    gl.toneMappingExposure = finite(scene.exposure, 1);
    applyAnimators(world.ctx.animators, t, p); world.sky.update(t); world.lights.update(t, p);
    world.lights.flash.intensity = world.fx.update(t);
    const targets = new Map<string, V3>();
    for (const c of world.chars) {
      const st = pathState(c.def, t, world.terrain.height, !!scene.terrain);
      c.wrap.position.set(...st.pos); c.wrap.rotation.y = st.face; targets.set(c.def.ref, st.pos);
      const tl = [...(c.def.actions || [])].sort((a, b) => a.from - b.from); let cur = c.def.action || 'idle', prev = cur, since = 99;
      for (const a of tl) if (t >= a.from) { prev = cur; cur = a.action; since = t - a.from; }
      if (st.moving && !LOCOMOTION.includes(cur)) cur = st.speed > 2.5 ? 'run' : 'walk';
      c.rig.setPose(cur, t, c.def.emotion || 'neutral', {from: prev, w: since / 0.3});
    }
    const cam = camera as THREE.PerspectiveCamera;
    const cs = computeCamera(scene, t, (id) => targets.get(id) || (world.ctx.named.get(id) ? (world.ctx.named.get(id)!.getWorldPosition(new THREE.Vector3()).toArray() as V3) : null));
    clearCamera(world.clearance, new THREE.Vector3(...cs.pos));
    cam.position.set(...cs.pos); cam.fov = cs.fov; cam.aspect = size.width / size.height; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.lookAt(...cs.look);
    gl.render(three, camera);
  }, [frame, world, size.width, size.height]);

  return null;
};
