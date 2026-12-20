import * as THREE from 'three';
import type {EffectDef, SkyDef, TerrainDef, V3} from './types';
import {DEG, clamp, fbm, finite, glowTexture, mix, rng, safeColor, smoothstep, v3} from './util';

// ---------------- Terrain ----------------
export interface Terrain {group: THREE.Group; height: (x: number, z: number) => number}
export const flatTerrain: Terrain = {group: new THREE.Group(), height: () => 0};

export function buildTerrain(d: TerrainDef): Terrain {
  const [W, D] = [clamp(finite(d.size?.[0], 100), 5, 600), clamp(finite(d.size?.[1], 100), 5, 600)];
  const H = finite(d.height, 8), freq = finite(d.frequency, 0.05), oct = clamp(Math.round(finite(d.octaves, 4)), 1, 6), seed = finite(d.seed, 1);
  const off = v3(d.position); const wl = d.water_level;
  const river = d.river && d.river.path?.length >= 2 ? d.river : undefined;
  const dseg = (px: number, pz: number, a: number[], b: number[]) => {
    const vx = b[0] - a[0], vz = b[1] - a[1]; const L = vx * vx + vz * vz || 1;
    const t = clamp(((px - a[0]) * vx + (pz - a[1]) * vz) / L, 0, 1); return Math.hypot(px - (a[0] + vx * t), pz - (a[1] + vz * t));
  };
  const height = (x: number, z: number) => {
    let h = (fbm(x * freq, z * freq, oct, seed, !!d.ridged) - 0.4) * H * 2;
    if (d.island) { const r = Math.hypot(x / (W / 2), z / (D / 2)); h = mix(h, -H * 0.4, smoothstep(0.55, 0.98, r)); }
    for (const f of d.flatten || []) { const r = Math.hypot(x - f.center[0], z - f.center[1]); h = mix(f.height, h, smoothstep(f.radius * 0.7, f.radius * 1.5, r)); }
    if (river) {
      let m = 1e9; for (let i = 0; i < river.path.length - 1; i++) m = Math.min(m, dseg(x, z, river.path[i], river.path[i + 1]));
      const w = finite(river.width, 4); const k = 1 - smoothstep(w * 0.4, w * 1.6, m);
      h = mix(h, (wl ?? 0) - finite(river.depth, 1.5), k);
    }
    return h + off[1];
  };
  const res = clamp(Math.round(finite(d.resolution, 80)), 8, 200);
  const g = new THREE.PlaneGeometry(W, D, res, res); g.rotateX(-Math.PI / 2);
  const pos = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) pos.setY(i, height(pos.getX(i), pos.getZ(i)));
  g.computeVertexNormals();
  const col = new Float32Array(pos.count * 3); const nrm = g.attributes.normal as THREE.BufferAttribute;
  const base = safeColor(d.base_color, '#4f7d3a'), high = safeColor(d.high_color, '#f2f4f8'), rock = safeColor(d.rock_color, '#6d675e'), low = safeColor(d.low_color, '#c2b280');
  const snow = finite(d.snow_line, H * 1.2 + off[1]); const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i), slope = 1 - nrm.getY(i);
    c.copy(base);
    if (wl !== undefined && y < wl + 0.6) c.lerp(low, smoothstep(wl + 0.6, wl, y));
    if (slope > 0.22) c.lerp(rock, smoothstep(0.22, 0.5, slope));
    if (y > snow) c.lerp(high, smoothstep(snow, snow + H * 0.25, y) * (slope > 0.6 ? 0.4 : 1));
    c.offsetHSL(0, 0, (fbm(pos.getX(i) * 0.5, pos.getZ(i) * 0.5, 2, seed + 9) - 0.5) * 0.06);
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const group = new THREE.Group();
  const mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.95, flatShading: true}));
  mesh.receiveShadow = true; mesh.castShadow = true; mesh.position.set(off[0], 0, off[2]); group.add(mesh);
  if (wl !== undefined) {
    const w = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.02, D * 1.02), new THREE.MeshStandardMaterial({
      color: safeColor(d.water_color, '#2f6fa8'), roughness: 0.12, metalness: 0.35, transparent: true, opacity: clamp(finite(d.water_opacity, 0.82), 0.1, 1)}));
    w.rotation.x = -Math.PI / 2; w.position.set(off[0], wl, off[2]); w.receiveShadow = true; group.add(w);
  }
  return {group, height};
}

// ---------------- Sky ----------------
export function buildSky(d: SkyDef | undefined) {
  const group = new THREE.Group(); const clouds: {g: THREE.Group; x0: number; sp: number}[] = [];
  if (!d) return {group, update: (_t: number) => {}};
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {top: {value: safeColor(d.top, '#4a86c8')}, bottom: {value: safeColor(d.bottom, '#cfe3f5')}},
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 bottom; varying vec3 vP;\nvoid main(){\n float h = clamp(vP.y*1.4+0.05,0.0,1.0);\n gl_FragColor = vec4(mix(bottom, top, pow(h,0.7)),1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(450, 32, 16), mat); dome.renderOrder = -10; group.add(dome);
  const glow = (color: THREE.Color, size: number, dir: THREE.Vector3) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTexture(), color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}));
    s.scale.set(size, size, 1); s.position.copy(dir.multiplyScalar(400)); group.add(s);
  };
  if (d.sun) {
    const az = d.sun.azimuth * DEG, el = d.sun.elevation * DEG; const dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    glow(safeColor(d.sun.color, '#fff3c4'), finite(d.sun.size, 90) * 2.2, dir.clone()); glow(new THREE.Color('#ffffff'), finite(d.sun.size, 90) * 0.7, dir.clone());
  }
  if (d.moon) { glow(new THREE.Color('#dfe8ff'), 55, new THREE.Vector3(-0.4, 0.55, -0.7).normalize()); glow(new THREE.Color('#f5f8ff'), 26, new THREE.Vector3(-0.4, 0.55, -0.7).normalize()); }
  const ns = clamp(Math.round(finite(d.stars, 0)), 0, 3000);
  if (ns) {
    const r = rng(5), p = new Float32Array(ns * 3);
    for (let i = 0; i < ns; i++) { const a = r() * Math.PI * 2, e = Math.asin(0.05 + r() * 0.95); p.set([Math.cos(a) * Math.cos(e) * 420, Math.sin(e) * 420, Math.sin(a) * Math.cos(e) * 420], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    group.add(new THREE.Points(g, new THREE.PointsMaterial({color: '#ffffff', size: 2.2, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.9})));
  }
  if (d.clouds) {
    const c = d.clouds; const r = rng(11); const cm = new THREE.MeshBasicMaterial({color: safeColor(c.color, '#ffffff'), transparent: true, opacity: clamp(finite(c.opacity, 0.85), 0.1, 1), fog: false, depthWrite: false});
    const sg = new THREE.SphereGeometry(1, 12, 8);
    for (let i = 0; i < clamp(Math.round(c.count), 0, 60); i++) {
      const g = new THREE.Group(); const k = 4 + Math.floor(r() * 4);
      for (let j = 0; j < k; j++) { const m = new THREE.Mesh(sg, cm); m.scale.set(7 + r() * 8, 2.5 + r() * 2.5, 5 + r() * 5); m.position.set((j - k / 2) * 8 + r() * 4, r() * 2, r() * 6); g.add(m); }
      const area = finite(c.area, 300); const x0 = (r() - 0.5) * area;
      g.position.set(x0, finite(c.height, 60) + r() * 15, (r() - 0.8) * area); group.add(g); clouds.push({g, x0, sp: finite(c.speed, 1) * (0.6 + r() * 0.8)});
    }
  }
  return {group, update: (t: number) => { for (const c of clouds) c.g.position.x = c.x0 + t * c.sp; }};
}

// ---------------- Particle effects ----------------
export interface EffectsRuntime {group: THREE.Group; update: (t: number) => number}
export function buildEffects(defs: EffectDef[] | undefined, heightAt: (x: number, z: number) => number): EffectsRuntime {
  const group = new THREE.Group(); const ups: ((t: number) => void)[] = []; const flashes: {times: number[]; bolt: THREE.Line; at: V3}[] = []; let flashLevel = 0;
  for (const [ei, d] of (defs || []).slice(0, 12).entries()) {
    const n = clamp(Math.round(finite(d.count, 400)), 1, 6000); const area = v3(d.area, [20, 12, 20]); const pos = v3(d.position, [0, 0, 0]);
    const spd = finite(d.speed, 1); const r = rng(100 + ei * 31); const col = safeColor(d.color, '#ffffff');
    const wind = d.wind || [0, 0];
    if (d.type === 'lightning') {
      const pts: THREE.Vector3[] = []; let x = pos[0], z = pos[2];
      for (let y = 40; y >= 0; y -= 4) { pts.push(new THREE.Vector3(x, y, z)); x += (r() - 0.5) * 5; z += (r() - 0.5) * 3; }
      const bolt = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({color: '#e8eeff', fog: false})); bolt.visible = false; group.add(bolt);
      flashes.push({times: d.times && d.times.length ? d.times : [1.5], bolt, at: pos}); continue;
    }
    if (d.type === 'rain') {
      const base = new Float32Array(n * 3); for (let i = 0; i < n; i++) base.set([(r() - 0.5) * area[0], r() * area[1], (r() - 0.5) * area[2]], i * 3);
      const g = new THREE.BufferGeometry(); const p = new Float32Array(n * 6); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
      const ls = new THREE.LineSegments(g, new THREE.LineBasicMaterial({color: col, transparent: true, opacity: 0.55, fog: true})); ls.frustumCulled = false; group.add(ls);
      const fall = 22 * spd, len = 0.9 * clamp(finite(d.size, 1), 0.3, 3);
      ups.push((t) => { for (let i = 0; i < n; i++) {
        const y = ((base[i * 3 + 1] - t * fall) % area[1] + area[1]) % area[1]; const x = pos[0] + base[i * 3] + wind[0] * (area[1] - y) * 0.05, z = pos[2] + base[i * 3 + 2] + wind[1] * (area[1] - y) * 0.05;
        p.set([x, pos[1] + y, z, x + wind[0] * 0.03 * len, pos[1] + y + len, z + wind[1] * 0.03 * len], i * 6); }
        (g.attributes.position as THREE.BufferAttribute).needsUpdate = true; });
      continue;
    }
    const kind = d.type; const rising = kind === 'fire' || kind === 'smoke' || kind === 'embers' || kind === 'sparks';
    const seeds = new Float32Array(n * 4); for (let i = 0; i < n; i++) seeds.set([r(), r(), r(), r()], i * 4);
    const g = new THREE.BufferGeometry(); const p = new Float32Array(n * 3), c = new Float32Array(n * 3);
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
    const additive = kind === 'fire' || kind === 'embers' || kind === 'sparks' || kind === 'fireflies';
    const defSize: Record<string, number> = {fire: 0.9, smoke: 1.8, embers: 0.18, sparks: 0.12, snow: 0.16, dust: 0.1, fireflies: 0.22, leaves: 0.2, bubbles: 0.25, confetti: 0.18};
    const pm = new THREE.PointsMaterial({size: finite(d.size, 1) * (defSize[kind] ?? 0.15), map: glowTexture(), vertexColors: true, transparent: true, depthWrite: false, opacity: kind === 'smoke' ? 0.5 : 1, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending});
    const pts = new THREE.Points(g, pm); pts.frustumCulled = false; group.add(pts);
    const hot = new THREE.Color('#fff2a0'), mid = new THREE.Color('#ff7a18'), dark = new THREE.Color('#300800'), tmp = new THREE.Color();
    let pl: THREE.PointLight | null = null;
    if (kind === 'fire' && d.light !== false) { pl = new THREE.PointLight('#ff8a30', 30, 18, 1.5); pl.position.set(pos[0], pos[1] + 0.8, pos[2]); group.add(pl); }
    ups.push((t) => {
      for (let i = 0; i < n; i++) {
        const [a, b, cc, e] = [seeds[i * 4], seeds[i * 4 + 1], seeds[i * 4 + 2], seeds[i * 4 + 3]];
        let x, y, z;
        if (rising) {
          const life = (kind === 'smoke' ? 3.2 : kind === 'fire' ? 0.9 : 2) / spd; const age = ((t / life + e) % 1 + 1) % 1; const h = area[1] * (kind === 'fire' ? 1 : 1.6);
          const sp = (1 - age * (kind === 'fire' ? 0.8 : 0)); x = pos[0] + (a - 0.5) * area[0] * sp + Math.sin(t * 2 + e * 20) * 0.15 * age + wind[0] * age * 2;
          y = pos[1] + age * h; z = pos[2] + (b - 0.5) * area[2] * sp + wind[1] * age * 2;
          if (kind === 'fire') tmp.copy(hot).lerp(mid, smoothstep(0, 0.4, age)).lerp(dark, smoothstep(0.4, 1, age));
          else if (kind === 'smoke') tmp.set('#8a8a8a').multiplyScalar(0.7 * (1 - age));
          else tmp.copy(hot).lerp(mid, age).multiplyScalar(1 - age);
          if (kind === 'smoke' || kind === 'fire') x += (a - 0.5) * age * 1.5;
        } else {
          const fall = kind === 'snow' ? -1.4 : kind === 'leaves' ? -1.1 : kind === 'bubbles' ? 0.6 : kind === 'confetti' ? -2.2 : kind === 'fireflies' ? 0 : -0.05;
          const H = area[1]; const yy = ((e * H + fall * spd * t) % H + H) % H;
          x = pos[0] + (a - 0.5) * area[0] + Math.sin(t * (0.6 + b) + cc * 9) * (kind === 'fireflies' ? 1.2 : 0.5) + wind[0] * t * 0.6;
          x = pos[0] + ((x - pos[0] + area[0] * 5) % area[0]) - area[0] / 2;
          y = pos[1] + yy + (kind === 'fireflies' ? Math.sin(t * 0.8 + a * 9) * 0.6 : 0); z = pos[2] + (cc - 0.5) * area[2] + Math.cos(t * (0.5 + a) + b * 9) * (kind === 'fireflies' ? 1.2 : 0.4);
          if (kind === 'fireflies') tmp.set(d.color || '#d8ff6a').multiplyScalar(0.25 + 0.75 * Math.max(0, Math.sin(t * 2.2 + e * 30)));
          else if (kind === 'confetti') tmp.setHSL(e, 0.9, 0.6); else tmp.copy(col);
        }
        p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z; c[i * 3] = tmp.r; c[i * 3 + 1] = tmp.g; c[i * 3 + 2] = tmp.b;
      }
      (g.attributes.position as THREE.BufferAttribute).needsUpdate = true; (g.attributes.color as THREE.BufferAttribute).needsUpdate = true;
      if (pl) pl.intensity = 30 * (0.8 + 0.25 * Math.sin(t * 17) * Math.sin(t * 7.3) + 0.1 * Math.sin(t * 31));
    });
  }
  return {group, update: (t) => {
    for (const u of ups) u(t);
    flashLevel = 0;
    for (const f of flashes) { let on = false; for (const ts of f.times) { const dt = t - ts; if (dt >= 0 && dt < 0.3) { on = true; flashLevel = Math.max(flashLevel, (dt < 0.08 ? 1 : dt < 0.14 ? 0.15 : dt < 0.2 ? 0.8 : 0.3) * 4); } } f.bolt.visible = on; }
    return flashLevel;
  }};
}
