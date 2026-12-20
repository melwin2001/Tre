import * as THREE from 'three';
import type {NodeDef, MaterialDef, RepeatDef, V3} from './types';
import {DEG, finite, rng, safeColor, v3, clamp} from './util';
import {Animator, makeAnimator} from './AnimationEngine';

export const LIMITS = {maxNodes: 4000, maxInstances: 5000, maxClones: 250, maxDepth: 8, maxSegments: 48};

export interface BuildCtx {
  prefabs: Record<string, NodeDef>; terrainHeight: (x: number, z: number) => number;
  animators: Animator[]; named: Map<string, THREE.Object3D>; mats: Map<string, THREE.Material>;
  stats: {nodes: number; instances: number; refused: number}; warnings: string[];
}
export const newCtx = (prefabs: Record<string, NodeDef>, h: (x: number, z: number) => number): BuildCtx =>
  ({prefabs, terrainHeight: h, animators: [], named: new Map(), mats: new Map(), stats: {nodes: 0, instances: 0, refused: 0}, warnings: []});

export function makeMaterial(m: MaterialDef | undefined, ctx: BuildCtx): THREE.Material {
  const d = m || {};
  const key = JSON.stringify(d);
  const hit = ctx.mats.get(key); if (hit) return hit;
  const mat = new THREE.MeshStandardMaterial({
    color: safeColor(d.color, '#9a9a9a'), roughness: clamp(finite(d.roughness, 0.8), 0, 1), metalness: clamp(finite(d.metalness, 0), 0, 1),
    flatShading: !!d.flat, wireframe: !!d.wireframe, side: d.double_sided ? THREE.DoubleSide : THREE.FrontSide,
  });
  if (d.emissive) { mat.emissive = safeColor(d.emissive, '#000000'); mat.emissiveIntensity = finite(d.emissive_intensity, 1); }
  if (d.opacity !== undefined && d.opacity < 1) { mat.transparent = true; mat.opacity = clamp(d.opacity, 0, 1); mat.depthWrite = d.opacity > 0.6; }
  ctx.mats.set(key, mat); return mat;
}

export function makeGeometry(n: NodeDef, ctx: BuildCtx): THREE.BufferGeometry | null {
  const s = (n.size || []).map((x) => finite(x, 1));
  const seg = clamp(Math.round(finite(n.segments, 16)), 3, LIMITS.maxSegments);
  switch (n.shape) {
    case 'box': return new THREE.BoxGeometry(s[0] ?? 1, s[1] ?? s[0] ?? 1, s[2] ?? s[0] ?? 1);
    case 'sphere': { const g = new THREE.SphereGeometry(s[0] ?? 0.5, seg, Math.max(6, seg >> 1)); if (s.length >= 3) g.scale(1, (s[1] || 1) / (s[0] || 1), (s[2] || 1) / (s[0] || 1)); return g; }
    case 'cylinder': return new THREE.CylinderGeometry(s[0] ?? 0.5, s[1] ?? s[0] ?? 0.5, s[2] ?? 1, seg);
    case 'cone': return new THREE.ConeGeometry(s[0] ?? 0.5, s[1] ?? 1, seg);
    case 'torus': return new THREE.TorusGeometry(s[0] ?? 0.5, s[1] ?? 0.12, 10, seg * 2);
    case 'plane': return new THREE.PlaneGeometry(s[0] ?? 1, s[1] ?? s[0] ?? 1);
    case 'capsule': return new THREE.CapsuleGeometry(s[0] ?? 0.25, s[1] ?? 0.5, 6, Math.max(8, seg >> 1));
    case 'ring': return new THREE.RingGeometry(s[0] ?? 0.3, s[1] ?? 0.5, seg * 2);
    case 'lathe': {
      const pts = (n.profile || []).filter((p) => p.length >= 2).slice(0, 64).map((p) => new THREE.Vector2(Math.max(0, finite(p[0])), finite(p[1])));
      if (pts.length < 2) { ctx.warnings.push(`lathe ${n.id || ''} needs >=2 profile points`); return null; }
      return new THREE.LatheGeometry(pts, seg * 2);
    }
    case 'extrude': {
      const pts = (n.profile || []).filter((p) => p.length >= 2).slice(0, 128);
      if (pts.length < 3) { ctx.warnings.push(`extrude ${n.id || ''} needs >=3 profile points`); return null; }
      const sh = new THREE.Shape(pts.map((p) => new THREE.Vector2(finite(p[0]), finite(p[1]))));
      const g = new THREE.ExtrudeGeometry(sh, {depth: s[0] ?? 1, bevelEnabled: false}); g.translate(0, 0, -(s[0] ?? 1) / 2); return g;
    }
    case 'tube': {
      const pts = (n.path || []).filter((p) => p.length >= 3).slice(0, 64).map((p) => new THREE.Vector3(finite(p[0]), finite(p[1]), finite(p[2])));
      if (pts.length < 2) { ctx.warnings.push(`tube ${n.id || ''} needs >=2 path points`); return null; }
      return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.min(pts.length * 8, 200), s[0] ?? 0.1, 8, false);
    }
  }
  return null;
}

function layout(r: RepeatDef, base: V3, ctx: BuildCtx, onTerrain: boolean) {
  const count = clamp(Math.round(finite(r.count, 1)), 1, LIMITS.maxInstances);
  const rand = rng(finite(r.seed, 1) * 7919 + 13);
  const out: {p: V3; s: number; ry: number; c: number}[] = [];
  const area = r.area || [10, 10]; const sp = v3(r.spacing, [1, 0, 0]); const rad = finite(r.radius, 5);
  const grid = Math.ceil(Math.sqrt(count));
  let guard = 0;
  for (let i = 0; i < count && guard < count * 20; i++, guard++) {
    let o: V3;
    if (r.layout === 'line') o = [sp[0] * i, sp[1] * i, sp[2] * i];
    else if (r.layout === 'grid') o = [((i % grid) - (grid - 1) / 2) * (area[0] / grid), 0, (Math.floor(i / grid) - (grid - 1) / 2) * (area[1] / grid)];
    else if (r.layout === 'ring') { const a = (i / count) * Math.PI * 2; o = [Math.cos(a) * rad, 0, Math.sin(a) * rad]; }
    else o = [(rand() - 0.5) * area[0], 0, (rand() - 0.5) * area[1]];
    if (r.avoid) { const dx = base[0] + o[0] - r.avoid.center[0], dz = base[2] + o[2] - r.avoid.center[1]; if (Math.hypot(dx, dz) < r.avoid.radius) { i--; continue; } }
    const sj = r.scale_jitter || [1, 1];
    const wx = base[0] + o[0], wz = base[2] + o[2];
    const y = (onTerrain || r.on_terrain) ? ctx.terrainHeight(wx, wz) - base[1] + o[1] : o[1];
    out.push({p: [o[0], y, o[2]], s: sj[0] + (sj[1] - sj[0]) * rand(), ry: r.rot_jitter_y ? rand() * Math.PI * 2 : 0, c: (rand() - 0.5) * 2 * finite(r.color_jitter, 0)});
  }
  return out;
}

export function buildNode(n: NodeDef, ctx: BuildCtx, depth = 0, inst?: {i: number; n: number}): THREE.Object3D | null {
  if (!n || typeof n !== 'object') return null;
  if (depth > LIMITS.maxDepth || ctx.stats.nodes >= LIMITS.maxNodes) { ctx.stats.refused++; return null; }
  ctx.stats.nodes++;
  if (n.shape === 'ref') {
    const pf = n.ref ? ctx.prefabs[n.ref] : undefined;
    if (!pf) { ctx.warnings.push(`unknown prefab ${n.ref}`); return null; }
    const merged: NodeDef = {...pf, id: n.id, position: n.position ?? pf.position, rotation: n.rotation ?? pf.rotation, scale: n.scale ?? pf.scale,
      repeat: n.repeat, anim: Object.keys({...(pf.anim || {}), ...(n.anim || {})}).length ? {...(pf.anim || {}), ...(n.anim || {})} : undefined, on_terrain: n.on_terrain ?? pf.on_terrain, material: n.material ?? pf.material};
    if (merged.shape === 'ref') { ctx.warnings.push('prefab cannot be a ref'); return null; }
    return buildNode(merged, ctx, depth + 1, inst);
  }
  const base = v3(n.position);
  const onT = !!n.on_terrain;

  // Repeat: instanced when it is a plain static mesh, cloned groups otherwise.
  if (n.repeat && !inst) {
    const pts = layout(n.repeat, base, ctx, onT);
    const leaf = n.shape !== 'group' && !(n.children && n.children.length) && !n.anim;
    if (leaf) {
      const g = makeGeometry(n, ctx); if (!g) return null;
      const room = LIMITS.maxInstances - ctx.stats.instances; const cnt = Math.min(pts.length, Math.max(0, room));
      if (cnt <= 0) { ctx.stats.refused++; g.dispose(); return null; }
      const im = new THREE.InstancedMesh(g, makeMaterial(n.material, ctx), cnt);
      const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), ps = new THREE.Vector3(), col = new THREE.Color();
      const rot = v3(n.rotation); const bs = typeof n.scale === 'number' ? [n.scale, n.scale, n.scale] : v3(n.scale, [1, 1, 1]);
      const baseCol = safeColor(n.material?.color, '#9a9a9a');
      for (let i = 0; i < cnt; i++) {
        const pt = pts[i]; e.set(rot[0] * DEG, rot[1] * DEG + pt.ry, rot[2] * DEG); q.setFromEuler(e);
        sc.set(bs[0] * pt.s, bs[1] * pt.s, bs[2] * pt.s); ps.set(pt.p[0], pt.p[1], pt.p[2]);
        m4.compose(ps, q, sc); im.setMatrixAt(i, m4);
        col.copy(baseCol).offsetHSL(0, 0, pt.c * 0.2); im.setColorAt(i, col);
      }
      ctx.stats.instances += cnt; im.position.set(base[0], base[1], base[2]);
      im.castShadow = n.cast_shadow !== false; im.receiveShadow = !!n.receive_shadow; im.frustumCulled = false;
      if (n.id) ctx.named.set(n.id, im);
      return im;
    }
    // Static repeated group/prefab: build once, then GPU-instance every mesh inside it (one draw call per mesh).
    const isStatic = (d: NodeDef, dep = 0): boolean => dep < 6 && !(d.anim && Object.keys(d.anim).length) && (d.shape === 'ref' ? !!(d.ref && ctx.prefabs[d.ref] && isStatic(ctx.prefabs[d.ref], dep + 1)) : (d.children || []).every((c) => isStatic(c, dep + 1)));
    if (isStatic(n)) {
      const proto = buildNode({...n, repeat: undefined, position: [0, 0, 0], rotation: [0, 0, 0], scale: 1, on_terrain: false}, ctx, depth + 1, {i: 0, n: 1});
      if (proto) {
        proto.updateMatrixWorld(true); const out = new THREE.Group(); out.position.set(base[0], base[1], base[2]);
        const room = LIMITS.maxInstances - ctx.stats.instances; const cnt = Math.min(pts.length, Math.max(0, room));
        const rot = v3(n.rotation); const bs = typeof n.scale === 'number' ? n.scale : 1;
        const inst: THREE.Matrix4[] = []; const q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), ps = new THREE.Vector3();
        for (let i = 0; i < cnt; i++) { const pt = pts[i]; e.set(rot[0] * DEG, rot[1] * DEG + pt.ry, rot[2] * DEG); q.setFromEuler(e); sc.setScalar(bs * pt.s); ps.set(...pt.p); inst.push(new THREE.Matrix4().compose(ps, q, sc)); }
        proto.traverse((o) => { const m = o as THREE.Mesh;
          if (!m.isMesh) return;
          const im = new THREE.InstancedMesh(m.geometry, m.material, cnt); const mm = new THREE.Matrix4();
          for (let i = 0; i < cnt; i++) { mm.multiplyMatrices(inst[i], m.matrixWorld); im.setMatrixAt(i, mm); }
          im.castShadow = m.castShadow; im.receiveShadow = m.receiveShadow; im.frustumCulled = false; out.add(im); });
        ctx.stats.instances += cnt; if (n.id) ctx.named.set(n.id, out); return out;
      }
    }
    const grp = new THREE.Group(); grp.position.set(base[0], base[1], base[2]);
    const cnt = Math.min(pts.length, LIMITS.maxClones);
    if (pts.length > cnt) ctx.warnings.push(`repeat of ${n.id || n.shape} clipped from ${pts.length} to ${cnt} (animated/group repeats are cloned)`);
    for (let i = 0; i < cnt; i++) {
      const pt = pts[i];
      const child = buildNode({...n, repeat: undefined, position: pt.p, on_terrain: false,
        rotation: [v3(n.rotation)[0], v3(n.rotation)[1] + pt.ry / DEG, v3(n.rotation)[2]],
        scale: (typeof n.scale === 'number' ? n.scale : 1) * pt.s * 1}, ctx, depth + 1, {i, n: cnt});
      if (child) grp.add(child);
    }
    return grp;
  }

  let obj: THREE.Object3D;
  if (n.shape === 'group') obj = new THREE.Group();
  else {
    const g = makeGeometry(n, ctx); if (!g) return null;
    const mesh = new THREE.Mesh(g, makeMaterial(n.material, ctx));
    mesh.castShadow = n.cast_shadow !== false && !(n.material?.opacity !== undefined && n.material.opacity < 0.5);
    mesh.receiveShadow = n.receive_shadow !== false; obj = mesh;
  }
  const pos = base.slice() as V3;
  if (onT && !inst) pos[1] += ctx.terrainHeight(pos[0], pos[2]);
  obj.position.set(pos[0], pos[1], pos[2]);
  const r = v3(n.rotation); obj.rotation.set(r[0] * DEG, r[1] * DEG, r[2] * DEG);
  const sc = typeof n.scale === 'number' ? [n.scale, n.scale, n.scale] : v3(n.scale, [1, 1, 1]);
  obj.scale.set(sc[0], sc[1], sc[2]);
  for (const c of n.children || []) { const co = buildNode(c, ctx, depth + 1); if (co) obj.add(co); }
  const an = makeAnimator(obj, n.anim, inst?.i ?? 0, inst?.n ?? 1); if (an) ctx.animators.push(an);
  if (n.id) ctx.named.set(n.id, obj);
  return obj;
}
