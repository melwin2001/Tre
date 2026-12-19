"""Exact Python port of the terrain height function in scene_engine/EnvironmentBuilder.ts (+ noise in util.ts), so QC can reason about
terrain WITHOUT rendering: place characters on the ground, detect a camera inside a hill, detect subjects hidden behind terrain."""
import math

M = 0xFFFFFFFF
def _smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / ((b - a) or 1))); return t * t * (3 - 2 * t)
def _mix(a, b, t): return a + (b - a) * t
def _hash2(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & M
    h = ((h ^ (h >> 13)) * 1274126177) & M; h ^= h >> 16
    return h / 4294967296
def _noise2(x, y, seed=0):
    xi, yi = math.floor(x), math.floor(y); xf, yf = x - xi, y - yi
    u, v = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
    return _mix(_mix(_hash2(xi, yi, seed), _hash2(xi + 1, yi, seed), u), _mix(_hash2(xi, yi + 1, seed), _hash2(xi + 1, yi + 1, seed), u), v)
def _fbm(x, y, octv, seed, ridged=False):
    amp, f, s, norm = 1.0, 1.0, 0.0, 0.0
    for i in range(octv):
        n = _noise2(x * f, y * f, seed + i * 17)
        if ridged: n = 1 - abs(n * 2 - 1)
        s += n * amp; norm += amp; amp *= 0.5; f *= 2
    return s / norm

def height_fn(t):
    if not t: return lambda x, z: 0.0
    W, D = t["size"]; H = t.get("height", 8); freq = t.get("frequency", 0.05); octv = t.get("octaves", 4); seed = t.get("seed", 1); off = (t.get("position") or [0, 0, 0])
    wl = t.get("water_level"); river = t.get("river")
    def seg(px, pz, a, b):
        vx, vz = b[0] - a[0], b[1] - a[1]; L = vx * vx + vz * vz or 1
        k = min(1.0, max(0.0, ((px - a[0]) * vx + (pz - a[1]) * vz) / L)); return math.hypot(px - (a[0] + vx * k), pz - (a[1] + vz * k))
    def h(x, z):
        v = (_fbm(x * freq, z * freq, octv, seed, bool(t.get("ridged"))) - 0.4) * H * 2
        if t.get("island"): v = _mix(v, -H * 0.4, _smooth(0.55, 0.98, math.hypot(x / (W / 2), z / (D / 2))))
        for f in t.get("flatten", []):
            r = math.hypot(x - f["center"][0], z - f["center"][1]); v = _mix(f["height"], v, _smooth(f["radius"] * 0.7, f["radius"] * 1.5, r))
        if river and len(river["path"]) >= 2:
            m = min(seg(x, z, river["path"][i], river["path"][i + 1]) for i in range(len(river["path"]) - 1)); w = river.get("width", 4)
            k = 1 - _smooth(w * 0.4, w * 1.6, m); v = _mix(v, (wl or 0) - river.get("depth", 1.5), k)
        return v + off[1]
    return h
