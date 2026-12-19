import * as THREE from 'three';
import type {CharacterDef, NodeDef} from './types';
import {clamp, finite, mix, safeColor} from './util';
import {buildNode, BuildCtx} from './GeometryBuilder';

export const ACTIONS = ['idle', 'stand', 'walk', 'run', 'sit', 'jump', 'wave', 'point', 'cook', 'fight', 'react', 'shock', 'cheer', 'sad', 'talk', 'carry', 'climb', 'kneel', 'look_around', 'sleep', 'dance'] as const;
export const EMOTIONS = ['neutral', 'happy', 'sad', 'angry', 'surprised', 'scared', 'tired'] as const;
export const LOCOMOTION = ['walk', 'run'];

type J = [number, number, number];
export interface Pose {j: Record<string, J>; y: number; rx: number; rz: number; mouth: number}

// Any character implementation (procedural today, rigged GLB tomorrow) only has to satisfy this interface.
export interface CharacterRig {
  root: THREE.Group;
  setPose(action: string, t: number, emotion: string, blend?: {from: string; w: number}): void;
  attachToHand(o: THREE.Object3D): void;
}

const JN = ['spine', 'head', 'shL', 'shR', 'elL', 'elR', 'hpL', 'hpR', 'knL', 'knR'];
const blank = (): Pose => ({j: {}, y: 0, rx: 0, rz: 0, mouth: 0});

export function poseFor(action: string, t: number, speed = 1.4): Pose {
  const P = blank(); const s = Math.sin, c = Math.cos; const set = (k: string, x = 0, y = 0, z = 0) => { P.j[k] = [x, y, z]; };
  set('shL', 0, 0, 0.1); set('shR', 0, 0, -0.1);
  const breathe = s(t * 1.7) * 0.02;
  switch (action) {
    case 'walk': case 'run': {
      const run = action === 'run'; const ph = t * Math.PI * 2 * (run ? Math.max(1, speed / 3.6) * 1.6 : Math.max(0.5, speed / 1.4)); const A = run ? 0.95 : 0.55;
      set('hpL', s(ph) * A); set('hpR', -s(ph) * A);
      set('knL', Math.max(0, -c(ph)) * (run ? 1.5 : 0.9)); set('knR', Math.max(0, c(ph)) * (run ? 1.5 : 0.9));
      set('shL', -s(ph) * (run ? 1 : 0.5), 0, 0.08); set('shR', s(ph) * (run ? 1 : 0.5), 0, -0.08);
      set('elL', run ? -1.3 : -0.2); set('elR', run ? -1.3 : -0.2); set('spine', run ? 0.25 : 0.04, s(ph) * 0.08, 0); set('head', run ? -0.15 : 0);
      P.y = Math.abs(c(ph)) * (run ? 0.09 : 0.03); break; }
    case 'sit': P.y = -0.46; set('hpL', -1.5); set('hpR', -1.5); set('knL', 1.5); set('knR', 1.5); set('shL', -0.5, 0, 0.1); set('shR', -0.5, 0, -0.1); set('elL', -0.9); set('elR', -0.9); set('spine', 0.05 + breathe); break;
    case 'jump': { const u = (t / 0.9) % 1; const h = 4 * u * (1 - u); P.y = h * 0.55; set('hpL', -h * 0.9); set('hpR', -h * 0.9); set('knL', h * 1.4); set('knR', h * 1.4); set('shL', 0, 0, 2.2 * h + 0.2); set('shR', 0, 0, -2.2 * h - 0.2); break; }
    case 'wave': set('shR', 0, 0, -2.7); set('elR', 0, 0, s(t * 9) * 0.55 - 0.3); set('shL', 0, 0, 0.1); set('head', 0, 0, s(t * 2) * 0.06); P.mouth = 0.1; set('spine', breathe); break;
    case 'point': set('shR', -1.55, 0, -0.15); set('elR', -0.1); set('spine', 0, -0.2, 0); set('head', 0, -0.2, 0); break;
    case 'cook': set('shR', -0.9 + s(t * 5) * 0.15, 0, -0.1); set('shL', -0.8, 0, 0.1); set('elR', -1.2 + s(t * 5) * 0.2); set('elL', -1.1); set('spine', 0.2); set('head', 0.3); break;
    case 'fight': { const u1 = Math.max(0, s(t * 7)), u2 = Math.max(0, s(t * 7 + Math.PI)); set('hpL', -0.4); set('hpR', 0.35); set('knL', 0.5); set('knR', 0.5);
      set('shR', -0.9 - 0.7 * u1, 0, -0.2); set('elR', -1.5 + 1.3 * u1); set('shL', -0.9 - 0.7 * u2, 0, 0.2); set('elL', -1.5 + 1.3 * u2); set('spine', 0.15, s(t * 7) * 0.3, 0); P.y = -0.08; break; }
    case 'react': case 'shock': set('shL', -0.5, 0, 0.9); set('shR', -0.5, 0, -0.9); set('elL', -1.1); set('elR', -1.1); set('head', -0.25); set('spine', -0.12 + s(t * 14) * 0.015); P.rx = -0.05; P.mouth = 0.9; break;
    case 'cheer': set('shL', 0, 0, 2.7 + s(t * 8) * 0.15); set('shR', 0, 0, -2.7 - s(t * 8) * 0.15); P.y = Math.abs(s(t * 6)) * 0.16; set('head', -0.2); P.mouth = 0.7; set('hpL', -0.15 * P.y * 4); set('hpR', -0.15 * P.y * 4); break;
    case 'sad': set('head', 0.5); set('spine', 0.18); set('shL', 0.15, 0, 0.05); set('shR', 0.15, 0, -0.05); P.y = -0.02; break;
    case 'talk': set('shR', -0.7 + s(t * 3.1) * 0.35, 0, -0.2); set('elR', -0.9 + s(t * 2.3) * 0.3); set('shL', -0.4 + s(t * 2.7) * 0.2, 0, 0.2); set('elL', -0.7); set('head', s(t * 3) * 0.06, s(t * 1.3) * 0.2, 0); P.mouth = Math.abs(s(t * 9)) * 0.8; break;
    case 'carry': set('shL', -0.95, 0, 0.1); set('shR', -0.95, 0, -0.1); set('elL', -1.0); set('elR', -1.0); set('spine', -0.05); break;
    case 'climb': { const ph = t * 4; set('shL', -2.5 + s(ph) * 0.5); set('shR', -2.5 - s(ph) * 0.5); set('hpL', -0.9 - s(ph) * 0.7); set('hpR', -0.9 + s(ph) * 0.7); set('knL', 1.2); set('knR', 1.2); set('spine', 0.1); break; }
    case 'kneel': P.y = -0.5; set('hpL', -1.5); set('knL', 1.5); set('hpR', -0.1); set('knR', 2.4); set('shL', -0.5, 0, 0.1); set('shR', -0.5, 0, -0.1); set('elL', -0.8); set('elR', -0.8); set('spine', 0.1); break;
    case 'look_around': set('head', 0, s(t * 0.9) * 0.9, 0); set('spine', 0, s(t * 0.9) * 0.2, breathe); break;
    case 'sleep': P.rx = -Math.PI / 2; P.y = 0.12; set('spine', breathe * 2); break;
    case 'dance': set('shL', 0, 0, 1.8 + s(t * 6) * 0.6); set('shR', 0, 0, -1.8 + s(t * 6 + 1.6) * 0.6); set('hpL', s(t * 6) * 0.4); set('hpR', -s(t * 6) * 0.4); set('knL', Math.max(0, s(t * 6)) * 0.8); set('knR', Math.max(0, -s(t * 6)) * 0.8); P.y = Math.abs(s(t * 6)) * 0.06; set('spine', 0, s(t * 3) * 0.3, s(t * 6) * 0.1); P.mouth = 0.4; break;
    default: set('spine', breathe, 0, 0); set('head', s(t * 0.5) * 0.04, s(t * 0.43) * 0.15, 0); set('elL', -0.1); set('elR', -0.1);
  }
  return P;
}
const mixPose = (a: Pose, b: Pose, w: number): Pose => {
  const out = blank(); out.y = mix(a.y, b.y, w); out.rx = mix(a.rx, b.rx, w); out.rz = mix(a.rz, b.rz, w); out.mouth = mix(a.mouth, b.mouth, w);
  for (const k of JN) { const p = a.j[k] || [0, 0, 0], q = b.j[k] || [0, 0, 0]; out.j[k] = [mix(p[0], q[0], w), mix(p[1], q[1], w), mix(p[2], q[2], w)]; }
  return out;
};

export function buildCharacter(def: CharacterDef, variant?: string): CharacterRig {
  const v = variant && def.variants?.[variant] ? def.variants[variant] : {};
  const outfit = {...def.outfit, ...v}; const acc = (v.accessories ?? def.accessories ?? []).map((a) => a.toLowerCase());
  const body = def.body || {height: 1.7, build: 1, head: 1}; const b = clamp(finite(body.build, 1), 0.7, 1.5), hs = clamp(finite(body.head, 1), 0.8, 1.4);
  const fem = body.gender_expression === 'feminine';
  const mats = new Map<string, THREE.MeshStandardMaterial>();
  const M = (col: string) => { let m = mats.get(col); if (!m) { m = new THREE.MeshStandardMaterial({color: safeColor(col, '#888'), roughness: 0.75}); mats.set(col, m); } return m; };
  const part = (g: THREE.BufferGeometry, col: string, parent: THREE.Object3D, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(g, M(col)); m.position.set(x, y, z); m.castShadow = true; parent.add(m); return m; };
  const grp = (parent: THREE.Object3D, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };
  const root = new THREE.Group(); const scaleG = grp(root); scaleG.scale.setScalar(clamp(finite(body.height, 1.7), 0.5, 2.6) / 1.7);
  const hips = grp(scaleG, 0, 0.95, 0); const J: Record<string, THREE.Object3D> = {};
  const longTop = ['jacket', 'coat', 'longsleeve', 'robe', 'hoodie', 'sweater', 'raincoat'].includes((outfit.style || '').toLowerCase());
  const dress = ['dress', 'robe', 'skirt'].includes((outfit.style || '').toLowerCase());
  // pelvis + legs
  part(new THREE.BoxGeometry(0.34 * b, 0.2, 0.22 * b), outfit.bottom, hips, 0, -0.02, 0);
  for (const [k, sx] of [['L', 1], ['R', -1]] as const) {
    const hp = grp(hips, sx * 0.09 * b, -0.05, 0); J['hp' + k] = hp;
    part(new THREE.CapsuleGeometry(0.075 * b, 0.34, 4, 8), outfit.bottom, hp, 0, -0.21, 0);
    const kn = grp(hp, 0, -0.43, 0); J['kn' + k] = kn;
    part(new THREE.CapsuleGeometry(0.065 * b, 0.34, 4, 8), outfit.bottom, kn, 0, -0.21, 0);
    part(new THREE.BoxGeometry(0.11, 0.07, 0.25), outfit.shoes, kn, 0, -0.45, 0.04);
  }
  if (dress) { const sk = part(new THREE.CylinderGeometry(0.17 * b, 0.3 * b, 0.45, 16), outfit.top, hips, 0, -0.18, 0); sk.name = 'skirt'; }
  // torso
  const spine = grp(hips, 0, 0.1, 0); J.spine = spine;
  part(new THREE.BoxGeometry(0.38 * b, 0.5, 0.23 * b), outfit.top, spine, 0, 0.27, 0);
  if (outfit.accent) part(new THREE.BoxGeometry(0.39 * b, 0.07, 0.24 * b), outfit.accent, spine, 0, 0.05, 0);
  // head
  const head = grp(spine, 0, 0.55, 0); J.head = head;
  part(new THREE.CylinderGeometry(0.05, 0.055, 0.1, 10), def.skin, head, 0, 0.04, 0);
  const hr = 0.125 * hs; const skull = part(new THREE.SphereGeometry(hr, 24, 18), def.skin, head, 0, 0.2, 0);
  skull.scale.set(1, 1.08, 1.02);
  const eyeCol = def.eyes || '#2a1c12'; const eyes: THREE.Object3D[] = [], brows: THREE.Object3D[] = [];
  for (const sx of [1, -1]) {
    const eg = grp(head, sx * hr * 0.4, 0.22, hr * 0.92); eyes.push(eg);
    part(new THREE.SphereGeometry(hr * 0.2, 10, 8), '#fafafa', eg, 0, 0, 0); part(new THREE.SphereGeometry(hr * 0.11, 10, 8), eyeCol, eg, 0, 0, hr * 0.14);
    const br = part(new THREE.BoxGeometry(hr * 0.5, hr * 0.09, hr * 0.08), def.hair.color, head, sx * hr * 0.4, 0.2 + hr * 0.38, hr * 0.94); brows.push(br);
  }
  const mouthArc = part(new THREE.TorusGeometry(hr * 0.22, hr * 0.035, 6, 12, Math.PI), '#7a2e2e', head, 0, 0.2 - hr * 0.42, hr * 0.97);
  const mouthOpen = part(new THREE.SphereGeometry(hr * 0.16, 10, 8), '#4a1414', head, 0, 0.2 - hr * 0.45, hr * 0.9); mouthOpen.scale.set(1, 0.05, 0.4);
  part(new THREE.ConeGeometry(hr * 0.09, hr * 0.25, 8), def.skin, head, 0, 0.2 - hr * 0.12, hr * 1.02).rotation.x = Math.PI / 2;
  // hair
  const hc = def.hair.color; const hy = 0.2;
  const hairStyle = (def.hair.style || 'short').toLowerCase();
  if (hairStyle !== 'bald') {
    const cap = part(new THREE.SphereGeometry(hr * 1.06, 20, 14, 0, Math.PI * 2, 0, Math.PI * (hairStyle === 'long' || hairStyle === 'ponytail' ? 0.62 : 0.52)), hc, head, 0, hy + 0.01, -0.005); cap.scale.set(1, 1.08, 1.04);
    if (hairStyle === 'long') part(new THREE.BoxGeometry(hr * 1.9, 0.34, hr * 0.7), hc, head, 0, hy - 0.12, -hr * 0.65);
    if (hairStyle === 'ponytail') part(new THREE.CapsuleGeometry(0.04, 0.22, 4, 8), hc, head, 0, hy - 0.05, -hr * 1.15);
    if (hairStyle === 'bun') part(new THREE.SphereGeometry(hr * 0.42, 12, 10), hc, head, 0, hy + hr * 1.05, -hr * 0.3);
    if (hairStyle === 'curly') for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2; part(new THREE.SphereGeometry(hr * 0.38, 8, 8), hc, head, Math.cos(a) * hr * 0.85, hy + hr * 0.6, Math.sin(a) * hr * 0.85 - 0.02); }
    if (hairStyle === 'mohawk') part(new THREE.BoxGeometry(hr * 0.3, hr * 0.7, hr * 1.6), hc, head, 0, hy + hr * 1.0, 0);
  }
  // accessories
  if (acc.includes('hat')) { part(new THREE.CylinderGeometry(hr * 1.3, hr * 1.3, 0.02, 20), outfit.accent || '#5b4032', head, 0, hy + hr * 0.78, 0); part(new THREE.CylinderGeometry(hr * 0.8, hr * 0.9, 0.12, 16), outfit.accent || '#5b4032', head, 0, hy + hr * 0.78 + 0.07, 0); }
  if (acc.includes('cap')) { part(new THREE.SphereGeometry(hr * 1.1, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), outfit.accent || '#c0392b', head, 0, hy + 0.02, 0); part(new THREE.BoxGeometry(hr * 1.3, 0.015, hr * 0.9), outfit.accent || '#c0392b', head, 0, hy + hr * 0.45, hr * 0.95); }
  if (acc.includes('glasses')) for (const sx of [1, -1]) part(new THREE.TorusGeometry(hr * 0.24, 0.008, 6, 16), '#1a1a1a', head, sx * hr * 0.4, 0.22, hr * 1.0);
  if (acc.includes('beard')) part(new THREE.BoxGeometry(hr * 1.4, hr * 0.7, hr * 0.5), hc, head, 0, 0.2 - hr * 0.7, hr * 0.62);
  if (acc.includes('scarf')) part(new THREE.TorusGeometry(0.11, 0.04, 8, 16), outfit.accent || '#c0392b', spine, 0, 0.52, 0).rotation.x = Math.PI / 2;
  if (acc.includes('backpack')) part(new THREE.BoxGeometry(0.28 * b, 0.38, 0.14), outfit.accent || '#3b5b3a', spine, 0, 0.28, -0.19 * b);
  if (acc.includes('tie')) part(new THREE.BoxGeometry(0.05, 0.28, 0.02), outfit.accent || '#a02020', spine, 0, 0.3, 0.12 * b);
  // arms
  let handR: THREE.Object3D = spine;
  for (const [k, sx] of [['L', 1], ['R', -1]] as const) {
    const sh = grp(spine, sx * 0.24 * b, 0.47, 0); J['sh' + k] = sh;
    const sleeve = longTop || dress ? outfit.top : outfit.top;
    part(new THREE.CapsuleGeometry(0.05 * b, 0.22, 4, 8), sleeve, sh, 0, -0.15, 0);
    const el = grp(sh, 0, -0.3, 0); J['el' + k] = el;
    part(new THREE.CapsuleGeometry(0.043 * b, 0.2, 4, 8), longTop ? outfit.top : def.skin, el, 0, -0.14, 0);
    const hand = grp(el, 0, -0.3, 0); part(new THREE.SphereGeometry(0.05, 10, 8), def.skin, hand, 0, 0, 0); if (k === 'R') handR = hand;
  }
  void fem; void mouthArc;
  const brM = (e: string) => ({angry: 0.45, sad: -0.4, scared: -0.3, surprised: 0, happy: 0, tired: -0.15, neutral: 0} as Record<string, number>)[e] ?? 0;
  const rig: CharacterRig = {
    root,
    attachToHand: (o) => { o.position.set(0, -0.05, 0.05); handR.add(o); },
    setPose(action, t, emotion, blend) {
      let p = poseFor(action, t); if (blend && blend.w < 1) p = mixPose(poseFor(blend.from, t), p, clamp(blend.w, 0, 1));
      hips.position.y = 0.95 + p.y; root.rotation.x = p.rx; root.rotation.z = p.rz;
      for (const k of JN) { const r = p.j[k] || [0, 0, 0]; J[k]?.rotation.set(r[0], r[1], r[2]); }
      const blink = (t * 0.37 + def.id.length * 0.13) % 1 < 0.03 ? 0.1 : 1; eyes.forEach((e) => e.scale.set(1, emotion === 'tired' ? 0.45 : blink, 1));
      const bt = brM(emotion); brows[0].rotation.z = bt; brows[1].rotation.z = -bt; brows.forEach((bw) => { bw.position.y = 0.2 + 0.125 * hs * (emotion === 'surprised' || emotion === 'scared' ? 0.55 : 0.38); });
      const smile = emotion === 'happy' ? 1 : emotion === 'sad' || emotion === 'angry' || emotion === 'tired' ? -1 : emotion === 'scared' ? -0.5 : 0.1;
      mouthArc.rotation.z = smile >= 0 ? Math.PI : 0; mouthArc.scale.set(1, Math.max(0.12, Math.abs(smile)), 1);
      const open = Math.max(p.mouth, emotion === 'surprised' || emotion === 'scared' ? 0.8 : 0); mouthOpen.scale.set(1, 0.05 + open * 1.2, 0.4); mouthArc.visible = open < 0.5;
    },
  };
  return rig;
}

export function attachHolding(rig: CharacterRig, def: NodeDef | undefined, ctx: BuildCtx) { if (!def) return; const o = buildNode(def, ctx); if (o) rig.attachToHand(o); }
