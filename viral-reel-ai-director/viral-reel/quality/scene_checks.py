"""Static (no-render) quality checks: empty scenes, camera framing maths, subject visibility, repetition, duration, map names, budgets.
Each issue: {scene, severity: error|warn, code, message}. Errors/warnings are fed back to the model by quality/revision.py."""
import difflib, json, math, os
from generation import schema as S
from quality.terrain import height_fn

ASPECT = 9 / 16

def _mix(a, b, t): return a + (b - a) * t
def _mixv(a, b, t): return [_mix(a[i], b[i], t) for i in range(3)]
def _ease(t, k):
    t = max(0, min(1, t))
    return t if k == "linear" else t * t if k == "in" else 1 - (1 - t) ** 2 if k == "out" else t * t * (3 - 2 * t)
def _sub(a, b): return [a[i] - b[i] for i in range(3)]
def _dot(a, b): return sum(a[i] * b[i] for i in range(3))
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def _norm(a):
    l = math.sqrt(_dot(a, a)) or 1e-9
    return [x / l for x in a]

def char_pos(c, t):
    p = c["position"]; pts = [[p[0], p[2]]] + [[q[0], q[-1]] for q in c.get("path", [])]
    dist = c.get("speed", 3.6 if c.get("action") == "run" else 1.4) * t; x, z = pts[0]
    for i in range(len(pts) - 1):
        dx, dz = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]; L = math.hypot(dx, dz)
        if L < 1e-4: continue
        if dist <= L: return [pts[i][0] + dx / L * dist, p[1], pts[i][1] + dz / L * dist]
        dist -= L; x, z = pts[i + 1]
    return [x, p[1], z]

def camera_at(scene, t, targets):
    shots = scene["camera"]["shots"]
    s = next((s for s in shots if s["start"] <= t < s["end"]), shots[-1])
    u = _ease((t - s["start"]) / max(1e-3, s["end"] - s["start"]), s.get("ease", "inout"))
    if s.get("orbit"):
        o = s["orbit"]; a = math.radians(_mix(o["start_deg"], o["end_deg"], u)); c = o["center"]
        pos = [c[0] + math.cos(a) * o["radius"], c[1] + o["height"], c[2] + math.sin(a) * o["radius"]]
    else: pos = _mixv(s["from"], s.get("to", s["from"]), u)
    f = targets.get(s.get("follow")) if s.get("follow") else None
    if f: look = [f[0], f[1] + 1.2, f[2]]
    elif s.get("orbit") and not s.get("look_at"): look = s["orbit"]["center"]
    else: look = _mixv(s.get("look_at", [0, 1, 0]), s.get("look_at_to", s.get("look_at", [0, 1, 0])), u)
    fov = _mix(s.get("fov", scene["camera"].get("fov", 50)), s.get("fov_to", s.get("fov", scene["camera"].get("fov", 50))), u)
    return pos, look, fov

def project(p, pos, look, fov):
    f = _norm(_sub(look, pos)); r = _norm(_cross(f, [0, 1, 0])); u = _cross(r, f); v = _sub(p, pos)
    z = _dot(v, f)
    if z < 0.2: return None
    th = math.tan(math.radians(fov) / 2)
    return _dot(v, r) / (z * th * ASPECT), _dot(v, u) / (z * th), z

def check_scene(scene, outline_prefabs=None) -> list[dict]:
    I = []; sid = scene["id"]
    def add(sev, code, msg): I.append({"scene": sid, "severity": sev, "code": code, "message": msg})
    rd = scene["renderer"]; chars = scene.get("characters", [])
    if rd == "cinematic3d" and not (scene.get("terrain") or scene.get("objects") or chars): add("error", "empty", "scene has no terrain, objects or characters")
    rich = len(scene.get("objects", [])) + len(chars) + len(scene.get("effects", []))
    if rd == "cinematic3d" and rich < 4 and not scene.get("terrain"): add("warn", "sparse", f"scene is sparse (only {rich} top-level elements): add set dressing, props, atmosphere")
    if rd == "cinematic3d" and not scene.get("sky") and not scene.get("background") and not scene.get("lights"): add("warn", "unlit", "no sky/background/lights: scene may be dark or default-lit")
    words = len(scene["narration"].split())
    if words / scene["duration"] > 3.4: add("warn", "pace", f"narration is {words} words in {scene['duration']}s ({words / scene['duration']:.1f} w/s); duration will be extended to fit the voice-over")
    dur = scene["duration"]; H = height_fn(scene.get("terrain")); has_t = bool(scene.get("terrain"))
    def cpos(c, t):
        p = char_pos(c, t)
        if has_t and c.get("on_terrain", True): p[1] = H(p[0], p[2]) + c["position"][1]
        return p
    # --- camera framing ---
    if rd == "cinematic3d" or scene.get("objects") or chars:
        for si, shot in enumerate(scene["camera"]["shots"]):
            seen = {c["ref"]: 0 for c in chars}; occl = {}; n = 0; small = 0; behind = 0; ground = 0; focus_hit = 0
            for k in range(5):
                t = shot["start"] + (shot["end"] - shot["start"]) * (0.1 + 0.2 * k); n += 1
                targets = {c["ref"]: cpos(c, t) for c in chars}
                pos, look, fov = camera_at(scene, t, targets)
                if (pos[1] < H(pos[0], pos[2]) + 0.4) if has_t else (pos[1] < 0.1): ground += 1
                for c in chars:
                    cp = cpos(c, t); sc = c.get("scale", 1.0)
                    a = project([cp[0], cp[1] + 0.9 * sc, cp[2]], pos, look, fov)
                    if a is None: behind += 1; continue
                    hidden = False
                    if has_t:  # line of sight: is a hill between the camera and the character's head?
                        hd = [cp[0], cp[1] + 1.5 * sc, cp[2]]
                        hidden = any(H(pos[0] + (hd[0] - pos[0]) * u, pos[2] + (hd[2] - pos[2]) * u) > pos[1] + (hd[1] - pos[1]) * u + 0.15 for u in [i / 30 for i in range(1, 29)])
                    if hidden: occl[c["ref"]] = occl.get(c["ref"], 0) + 1
                    elif abs(a[0]) <= 1.0 and abs(a[1]) <= 1.1: seen[c["ref"]] += 1
                    h = project([cp[0], cp[1] + 1.8 * sc, cp[2]], pos, look, fov); fz = project([cp[0], cp[1], cp[2]], pos, look, fov)
                    if h and fz and abs(h[1] - fz[1]) / 2 < 0.05: small += 1
            lab = f"shot {si + 1} ({shot.get('type') or 'unnamed'}, {shot['start']:.1f}-{shot['end']:.1f}s)"
            subj = shot.get("follow") or scene.get("focus")
            for ref, cnt in seen.items():
                if occl.get(ref, 0) > n * 0.4:
                    add("error" if ref == subj or ref in {c["ref"] for c in chars} and len(chars) <= 2 else "warn", "subject_occluded", f"{lab}: {ref} is hidden behind terrain (a hill blocks the line of sight) - raise the camera, move it, or move the character")
                elif cnt <= n * 0.4:
                    if ref == subj: add("error", "subject_out_of_frame", f"{lab}: {ref} is the subject but is outside the portrait frame in most of the shot - move/aim the camera or move the character (visible width at distance D is only ~0.46*D at fov 45)")
                    elif len(chars) > 1 and any(w in (shot.get("type") or "") for w in ("wide", "medium", "orbit", "establishing")): add("warn", "character_out_of_frame", f"{lab}: {ref} is mostly outside the frame - pull the camera back or reposition characters")
            if chars and not any(v > n * 0.4 for v in seen.values()) and any(w in (shot.get("type") or "") for w in ("close", "medium", "follow", "tracking", "orbit")): add("warn", "no_subject", f"{lab}: no character visible")
            if small > n * len(chars) * 0.6 and chars and not any(w in (shot.get("type") or "") for w in ("aerial", "establishing", "wide")): add("warn", "subject_tiny", f"{lab}: characters are tiny in frame")
            if ground > n // 3: add("error", "camera_underground", f"{lab}: camera is below/inside the ground or terrain at its position - raise it or move it")
            if chars and all(occl.get(c["ref"], 0) > n * 0.4 for c in chars) and len(chars) > 2: add("error", "subject_occluded", f"{lab}: all characters are hidden behind terrain")
    # --- map names ---
    return I

_MAP_NAMES = None
def map_names():
    global _MAP_NAMES
    if _MAP_NAMES is None:
        p = os.path.join("node_modules", "world-atlas", "countries-110m.json")
        try: _MAP_NAMES = [g["properties"]["name"] for g in json.load(open(p))["objects"]["countries"]["geometries"]]
        except Exception: _MAP_NAMES = []
    return _MAP_NAMES

ALIASES = {"usa": "United States of America", "us": "United States of America", "united states": "United States of America", "uk": "United Kingdom", "uae": "United Arab Emirates", "czech republic": "Czechia", "drc": "Dem. Rep. Congo"}
def fix_map_names(scene) -> list[str]:
    fixes = []; ov = scene.get("overlay")
    if scene["renderer"] != "map" or not ov or not map_names(): return fixes
    names = map_names(); out = []
    for h in ov.get("highlight", []):
        if h in names: out.append(h); continue
        a = ALIASES.get(h.lower().strip()) or next((n for n in names if n.lower() == h.lower()), None) or next(iter(difflib.get_close_matches(h, names, 1, 0.75)), None)
        if a: out.append(a); fixes.append(f"map highlight {h!r} -> {a!r}")
        else: fixes.append(f"map highlight {h!r} is not a known country name, removed")
    ov["highlight"] = out; return fixes

def check_repetition(scenes) -> list[dict]:
    def fp(s):
        sky = s.get("sky") or {}
        return {"r": s["renderer"], "sky": (sky.get("top"), sky.get("bottom")), "pal": (s.get("palette") or [None])[0], "cam": tuple(x.get("type") for x in s["camera"]["shots"]), "fx": frozenset(e["type"] for e in s.get("effects", [])),
                "shapes": frozenset(n["shape"] if n["shape"] != "ref" else n.get("ref") for n in s.get("objects", [])), "terrain": bool(s.get("terrain")), "chars": frozenset(c["ref"] + c["action"] for c in s.get("characters", []))}
    I = []
    for a, b in zip(scenes, scenes[1:]):
        fa, fb = fp(a), fp(b); score = sum(fa[k] == fb[k] for k in fa) / len(fa)
        if score >= 0.75 and b["renderer"] == "cinematic3d": I.append({"scene": b["id"], "severity": "warn", "code": "repetitive", "message": f"looks too similar to the previous scene {a['id']} (same sky/palette/camera/effects/props): change the location, time of day, palette or camera language"})
    return I

def check_story(story) -> list[dict]:
    I = []
    for s in story["scenes"]: I += check_scene(s)
    I += check_repetition(story["scenes"])
    tot = sum(s["duration"] for s in story["scenes"])
    if tot > S.LIMITS["total_max"]: I.append({"scene": "*", "severity": "warn", "code": "long", "message": f"total {tot:.0f}s is long"})
    return I
