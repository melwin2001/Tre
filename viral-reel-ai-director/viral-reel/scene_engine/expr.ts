// Tiny safe expression language for animation: no eval, no property access, whitelisted functions only.
import {clamp, mix, smoothstep, noise2} from './util';

type Vars = Record<string, number>;
type Fn = (v: Vars) => number;
const F: Record<string, (...a: number[]) => number> = {
  sin: Math.sin, cos: Math.cos, tan: Math.tan, abs: Math.abs, sqrt: Math.sqrt, floor: Math.floor, ceil: Math.ceil, round: Math.round,
  min: Math.min, max: Math.max, pow: Math.pow, clamp, mix, smoothstep,
  fract: (x) => x - Math.floor(x), sign: Math.sign, step: (e, x) => (x < e ? 0 : 1),
  noise: (x, s = 0) => noise2(x, 0.5, s) * 2 - 1, pingpong: (x, l = 1) => { const m = ((x % (2 * l)) + 2 * l) % (2 * l); return m > l ? 2 * l - m : m; },
};
const CONST: Record<string, number> = {pi: Math.PI, tau: Math.PI * 2};
export const VARS = ['t', 'p', 'i', 'n', 'x', 'y', 'z'];

const cache = new Map<string, Fn | null>();
export function compileExpr(src: string): Fn | null {
  if (cache.has(src)) return cache.get(src)!;
  let fn: Fn | null = null;
  try {
    const toks = src.match(/\d+\.?\d*(?:e[+-]?\d+)?|\.\d+|[A-Za-z_]\w*|[-+*/%^(),]/gi) || [];
    if (toks.join('').length < src.replace(/\s+/g, '').length) throw new Error('bad characters');
    let pos = 0;
    const peek = () => toks[pos], next = () => toks[pos++];
    const expect = (c: string) => { if (next() !== c) throw new Error('expected ' + c); };
    const expr = (): Fn => { let l = term(); while (peek() === '+' || peek() === '-') { const op = next(), r = term(), a = l; l = op === '+' ? (v) => a(v) + r(v) : (v) => a(v) - r(v); } return l; };
    const term = (): Fn => { let l = unary(); while (peek() === '*' || peek() === '/' || peek() === '%') { const op = next(), r = unary(), a = l; l = op === '*' ? (v) => a(v) * r(v) : op === '/' ? (v) => { const d = r(v); return d ? a(v) / d : 0; } : (v) => { const d = r(v); return d ? a(v) % d : 0; }; } return l; };
    const unary = (): Fn => { if (peek() === '-') { next(); const a = unary(); return (v) => -a(v); } if (peek() === '+') { next(); return unary(); } return power(); };
    const power = (): Fn => { const b = atom(); if (peek() === '^') { next(); const e = unary(); return (v) => Math.pow(b(v), e(v)); } return b; };
    const atom = (): Fn => {
      const t = next(); if (t === undefined) throw new Error('unexpected end');
      if (t === '(') { const e = expr(); expect(')'); return e; }
      if (/^[\d.]/.test(t)) { const n = parseFloat(t); return () => n; }
      if (/^[A-Za-z_]/.test(t)) {
        const name = t.toLowerCase();
        if (peek() === '(') {
          next(); const args: Fn[] = []; if (peek() !== ')') { args.push(expr()); while (peek() === ',') { next(); args.push(expr()); } } expect(')');
          const f = F[name]; if (!f) throw new Error('unknown function ' + name);
          return (v) => f(...args.map((a) => a(v)));
        }
        if (name in CONST) { const c = CONST[name]; return () => c; }
        if (VARS.includes(name)) return (v) => v[name] ?? 0;
        throw new Error('unknown variable ' + name);
      }
      throw new Error('unexpected ' + t);
    };
    const f = expr(); if (pos < toks.length) throw new Error('trailing tokens');
    fn = f;
  } catch (e) { console.warn(`[expr] cannot compile "${src}": ${(e as Error).message}`); fn = null; }
  cache.set(src, fn); return fn;
}
export function evalExpr(src: string, vars: Vars, fallback = 0): number {
  const f = compileExpr(src); if (!f) return fallback;
  const r = f(vars); return isFinite(r) ? r : fallback;
}
