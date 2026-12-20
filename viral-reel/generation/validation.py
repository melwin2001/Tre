"""Validate + normalise everything the LLM produces BEFORE it reaches the renderer.
Hard problems -> `errors` (the model is asked to fix them). Everything repairable is repaired silently into `warnings` (logged)."""
import math, re
from . import schema as S

Out = tuple  # (result, errors, warnings)

# ---------- primitives ----------
def num(x, d, lo, hi):
    try: v = float(x)
    except (TypeError, ValueError): return d
    return d if (math.isnan(v) or math.isinf(v)) else max(lo, min(hi, v))

def vec3(x, d, lim=S.LIMITS["pos"]):
    if isinstance(x, (list, tuple)) and len(x) >= 3: return [round(num(x[i], d[i], -lim, lim), 4) for i in range(3)]
    if isinstance(x, (list, tuple)) and len(x) == 2: return [round(num(x[0], d[0], -lim, lim), 4), d[1], round(num(x[1], d[2], -lim, lim), 4)]
    return list(d)

HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
def color(c, d, warns=None, where=""):
    if isinstance(c, str):
        s = c.strip()
        if HEX.match(s): return s
        if s.lower() in S.CSS_COLORS: return s.lower()
        m = re.match(r"^([0-9a-fA-F]{6})$", s)
        if m: return "#" + s
    if c is not None and warns is not None: warns.append(f"{where}: invalid colour {c!r} -> {d}")
    return d

# ---------- expression syntax (mirror of scene_engine/expr.ts) ----------
FUNCS = {"sin", "cos", "tan", "abs", "sqrt", "floor", "ceil", "round", "min", "max", "pow", "clamp", "mix", "smoothstep", "fract", "sign", "step", "noise", "pingpong"}
CONSTS = {"pi", "tau"}; VARS = {"t", "p", "i", "n", "x", "y", "z"}
def check_expr(src) -> str | None:
    if not isinstance(src, str): return "expression must be a string"
    if len(src) > 200: return "expression too long"
    toks = re.findall(r"\d+\.?\d*(?:e[+-]?\d+)?|\.\d+|[A-Za-z_]\w*|[-+*/%^(),]", src, flags=re.I)
    if "".join(toks) != re.sub(r"\s+", "", src): return "illegal characters (only numbers, t p i n, + - * / % ^ ( ) , and whitelisted functions)"
    pos = [0]
    def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
    def nxt():
        pos[0] += 1; return toks[pos[0] - 1] if pos[0] <= len(toks) else None
    def expr():
        term()
        while peek() in ("+", "-"): nxt(); term()
    def term():
        unary()
        while peek() in ("*", "/", "%"): nxt(); unary()
    def unary():
        if peek() in ("-", "+"): nxt(); return unary()
        atom()
        if peek() == "^": nxt(); unary()
    def atom():
        t = nxt()
        if t is None: raise ValueError("unexpected end")
        if t == "(": expr(); 
        elif re.match(r"^[\d.]", t): return
        elif re.match(r"^[A-Za-z_]", t):
            n = t.lower()
            if peek() == "(":
                if n not in FUNCS: raise ValueError(f"unknown function {n}")
                nxt()
                if peek() != ")":
                    expr()
                    while peek() == ",": nxt(); expr()
                if nxt() != ")": raise ValueError("expected )")
            elif n not in CONSTS and n not in VARS: raise ValueError(f"unknown variable {n}")
            return
        else: raise ValueError(f"unexpected {t}")
        if nxt() != ")": raise ValueError("expected )")
    try:
        expr()
        if pos[0] < len(toks): return "trailing tokens"
    except ValueError as e: return str(e)
    return None

# ---------- scene graph ----------
def norm_material(m, warns, where):
    if not isinstance(m, dict): return None
    o = {}
    if "color" in m: o["color"] = color(m["color"], "#9a9a9a", warns, where)
    for k, lo, hi in (("roughness", 0, 1), ("metalness", 0, 1), ("opacity", 0, 1), ("emissive_intensity", 0, 10)):
        if k in m: o[k] = round(num(m[k], 1 if k != "metalness" else 0, lo, hi), 3)
    if "emissive" in m: o["emissive"] = color(m["emissive"], "#000000", warns, where)
    for k in ("flat", "wireframe", "double_sided"):
        if m.get(k): o[k] = True
    return o

SIZE_DEFAULTS = {"box": [1, 1, 1], "sphere": [0.5], "cylinder": [0.5, 0.5, 1], "cone": [0.5, 1], "torus": [0.5, 0.12], "plane": [1, 1], "capsule": [0.25, 0.5], "ring": [0.3, 0.5], "extrude": [1], "tube": [0.1]}

def norm_node(n, ctx, st, warns, errors, depth=0, path="obj"):
    if not isinstance(n, dict): warns.append(f"{path}: not an object, dropped"); return None
    if depth > 7: warns.append(f"{path}: nesting too deep, dropped"); return None
    st["nodes"] += 1
    if st["nodes"] > S.LIMITS["scene_nodes"]: errors.append(f"too many nodes (>{S.LIMITS['scene_nodes']}); use prefabs + repeat instead of listing objects one by one") if not st.get("limit_reported") else None; st["limit_reported"] = True; return None
    shape = str(n.get("shape", "")).lower().strip(); shape = S.SHAPE_ALIASES.get(shape, shape)
    if shape not in S.SHAPES: warns.append(f"{path}: unknown shape {n.get('shape')!r}, dropped (build it from primitives instead)"); return None
    o: dict = {"shape": shape}
    if n.get("id"): o["id"] = re.sub(r"[^\w\-]", "_", str(n["id"]))[:40]
    if shape == "ref":
        r = n.get("ref")
        if r not in ctx["prefabs"]: warns.append(f"{path}: unknown prefab {r!r}, dropped"); return None
        o["ref"] = r
    elif shape in SIZE_DEFAULTS:
        raw = n.get("size"); raw = raw if isinstance(raw, list) else ([raw] if isinstance(raw, (int, float)) else [])
        d = SIZE_DEFAULTS[shape]; o["size"] = [round(num(raw[i] if i < len(raw) else d[min(i, len(d) - 1)], d[min(i, len(d) - 1)], 0.001, S.LIMITS["size"]), 4) for i in range(max(len(raw), len(d)) if shape in ("sphere", "box") else len(d))][:3]
        if shape == "sphere" and len(o["size"]) == 2: o["size"] = o["size"][:1]
    if shape in ("lathe", "extrude"):
        pr = [[num(p[0], 0, -S.LIMITS["size"], S.LIMITS["size"]), num(p[1], 0, -S.LIMITS["size"], S.LIMITS["size"])] for p in (n.get("profile") or []) if isinstance(p, list) and len(p) >= 2][:96]
        if len(pr) < (2 if shape == "lathe" else 3): warns.append(f"{path}: {shape} needs a 'profile' with enough points, dropped"); return None
        o["profile"] = pr
    if shape == "tube":
        pa = [vec3(p, [0, 0, 0]) for p in (n.get("path") or []) if isinstance(p, list) and len(p) >= 3][:48]
        if len(pa) < 2: warns.append(f"{path}: tube needs a 'path' of >=2 [x,y,z] points, dropped"); return None
        o["path"] = pa
    if n.get("segments") is not None: o["segments"] = int(num(n["segments"], 16, 3, 48))
    if "position" in n: o["position"] = vec3(n["position"], [0, 0, 0])
    if "rotation" in n: o["rotation"] = vec3(n["rotation"], [0, 0, 0], 3600)
    if "scale" in n:
        sc = n["scale"]; o["scale"] = round(num(sc, 1, 0.001, 500), 4) if isinstance(sc, (int, float)) else vec3(sc, [1, 1, 1], 500)
    m = norm_material(n.get("material"), warns, path)
    if m is None and shape not in ("group", "ref"): m = {"color": "#9a9a9a"}
    if m is not None: o["material"] = m
    for k in ("cast_shadow", "receive_shadow", "on_terrain"):
        if isinstance(n.get(k), bool): o[k] = n[k]
    if isinstance(n.get("anim"), dict):
        a = {}
        for k, v in n["anim"].items():
            if not re.match(r"^(position|rotation|scale)(\.[xyz])?$|^visible$", str(k)): warns.append(f"{path}: unsupported anim property {k!r}"); continue
            err = check_expr(str(v))
            if err: warns.append(f"{path}: anim {k}={v!r} invalid ({err}), dropped")
            else: a[k] = str(v)
        if a: o["anim"] = a
    if isinstance(n.get("repeat"), dict):
        r = n["repeat"]; lay = r.get("layout", "scatter")
        ro = {"count": int(num(r.get("count"), 1, 1, S.LIMITS["repeat_count"])), "layout": lay if lay in ("scatter", "line", "grid", "ring") else "scatter"}
        if "area" in r: a = r["area"]; ro["area"] = [round(num(a[0], 10, 0.1, 2000), 3), round(num(a[1], 10, 0.1, 2000), 3)] if isinstance(a, list) and len(a) >= 2 else [10, 10]
        if "spacing" in r: ro["spacing"] = vec3(r["spacing"], [1, 0, 0], 500)
        if "radius" in r: ro["radius"] = round(num(r["radius"], 5, 0.1, 1000), 3)
        ro["seed"] = int(num(r.get("seed"), 1, 0, 99999))
        sj = r.get("scale_jitter")
        if isinstance(sj, list) and len(sj) >= 2: ro["scale_jitter"] = [round(num(sj[0], 1, 0.05, 20), 3), round(num(sj[1], 1, 0.05, 20), 3)]
        for k in ("rot_jitter_y", "on_terrain"):
            if isinstance(r.get(k), bool): ro[k] = r[k]
        if "color_jitter" in r: ro["color_jitter"] = round(num(r["color_jitter"], 0, 0, 1), 3)
        av = r.get("avoid")
        if isinstance(av, dict) and isinstance(av.get("center"), list) and len(av["center"]) >= 2: ro["avoid"] = {"center": [num(av["center"][0], 0, -2000, 2000), num(av["center"][1], 0, -2000, 2000)], "radius": num(av.get("radius"), 5, 0, 1000)}
        o["repeat"] = ro
    kids = n.get("children")
    if isinstance(kids, list) and shape == "group":
        ch = [norm_node(c, ctx, st, warns, errors, depth + 1, f"{path}.{shape}[{i}]") for i, c in enumerate(kids[:80])]
        ch = [c for c in ch if c]
        if ch: o["children"] = ch
    elif isinstance(kids, list) and kids and shape != "group":
        warns.append(f"{path}: only 'group' nodes may have children; children ignored")
    return o

def norm_terrain(t, warns):
    if not isinstance(t, dict): return None
    sz = t.get("size", [100, 100]); sz = [num(sz[0], 100, 10, 600), num(sz[1], 100, 10, 600)] if isinstance(sz, list) and len(sz) >= 2 else [100, 100]
    o = {"size": sz, "resolution": int(num(t.get("resolution"), 80, 16, 160)), "seed": int(num(t.get("seed"), 1, 0, 9999)), "height": num(t.get("height"), 6, 0, 80),
         "frequency": num(t.get("frequency"), 0.05, 0.005, 0.5), "octaves": int(num(t.get("octaves"), 4, 1, 6))}
    for k in ("ridged", "island"):
        if t.get(k): o[k] = True
    for k, d in (("base_color", "#4f7d3a"), ("low_color", "#c2b280"), ("high_color", "#f2f4f8"), ("rock_color", "#6d675e"), ("water_color", "#2f6fa8")):
        if k in t: o[k] = color(t[k], d, warns, "terrain." + k)
    for k, lo, hi in (("snow_line", -50, 200), ("water_level", -50, 100), ("water_opacity", 0.1, 1)):
        if k in t: o[k] = num(t[k], 0, lo, hi)
    fl = []
    for f in (t.get("flatten") or [])[:8]:
        if isinstance(f, dict) and isinstance(f.get("center"), list) and len(f["center"]) >= 2: fl.append({"center": [num(f["center"][0], 0, -600, 600), num(f["center"][1], 0, -600, 600)], "radius": num(f.get("radius"), 10, 1, 300), "height": num(f.get("height"), 0, -50, 100)})
    if fl: o["flatten"] = fl
    rv = t.get("river")
    if isinstance(rv, dict) and isinstance(rv.get("path"), list):
        pts = [[num(p[0], 0, -600, 600), num(p[1], 0, -600, 600)] for p in rv["path"] if isinstance(p, list) and len(p) >= 2][:30]
        if len(pts) >= 2: o["river"] = {"path": pts, "width": num(rv.get("width"), 4, 0.5, 80), "depth": num(rv.get("depth"), 1.5, 0.2, 20)}
    if "position" in t: o["position"] = vec3(t["position"], [0, 0, 0])
    return o

def norm_sky(s, warns):
    if not isinstance(s, dict): return None
    o = {}
    for k, d in (("top", "#4a86c8"), ("bottom", "#cfe3f5")):
        if k in s: o[k] = color(s[k], d, warns, "sky." + k)
    sun = s.get("sun")
    if isinstance(sun, dict): o["sun"] = {"azimuth": num(sun.get("azimuth"), 40, -360, 360), "elevation": num(sun.get("elevation"), 40, -10, 90), "color": color(sun.get("color"), "#fff3c4"), "intensity": num(sun.get("intensity"), 2.4, 0, 10), "size": num(sun.get("size"), 90, 10, 300)}
    if s.get("moon"): o["moon"] = True
    if s.get("stars"): o["stars"] = int(num(s["stars"], 0, 0, 3000))
    c = s.get("clouds")
    if isinstance(c, dict): o["clouds"] = {"count": int(num(c.get("count"), 10, 0, 60)), "height": num(c.get("height"), 60, 10, 200), "color": color(c.get("color"), "#ffffff"), "opacity": num(c.get("opacity"), 0.85, 0.1, 1), "area": num(c.get("area"), 300, 50, 1000), "speed": num(c.get("speed"), 1, 0, 30)}
    if not o.get("top") and not o.get("bottom"): o.update({"top": "#4a86c8", "bottom": "#cfe3f5"})
    return o

def norm_lights(ls, warns):
    out = []
    for i, l in enumerate((ls or [])[:S.LIMITS["lights"]]):
        if not isinstance(l, dict) or l.get("type") not in S.LIGHTS: warns.append(f"light[{i}]: bad type, dropped"); continue
        o = {"type": l["type"], "color": color(l.get("color"), "#ffffff", warns, f"light[{i}]"), "intensity": num(l.get("intensity"), 1, 0, 20)}
        if l["type"] == "hemisphere": o["ground_color"] = color(l.get("ground_color"), "#444444")
        for k, d in (("position", [10, 20, 10]), ("target", [0, 0, 0])):
            if k in l: o[k] = vec3(l[k], d)
        if "angle" in l: o["angle"] = num(l["angle"], 35, 5, 80)
        if "distance" in l: o["distance"] = num(l["distance"], 30, 1, 500)
        if isinstance(l.get("cast_shadow"), bool): o["cast_shadow"] = l["cast_shadow"]
        if l.get("intensity_expr"):
            e = check_expr(str(l["intensity_expr"]))
            if e: warns.append(f"light[{i}]: intensity_expr invalid ({e}), dropped")
            else: o["intensity_expr"] = str(l["intensity_expr"])
        out.append(o)
    return out

def norm_effects(es, warns):
    out = []
    for i, e in enumerate((es or [])[:S.LIMITS["effects"]]):
        if not isinstance(e, dict) or e.get("type") not in S.EFFECTS: warns.append(f"effect[{i}]: unknown type {e.get('type') if isinstance(e, dict) else e!r}, dropped (allowed: {S.EFFECTS})"); continue
        o = {"type": e["type"], "position": vec3(e.get("position"), [0, 0, 0]), "area": vec3(e.get("area"), [20, 12, 20], 500), "count": int(num(e.get("count"), 300, 1, 4000)),
             "size": num(e.get("size"), 1, 0.1, 5), "speed": num(e.get("speed"), 1, 0.05, 10)}
        if e.get("color"): o["color"] = color(e["color"], "#ffffff", warns, f"effect[{i}]")
        w = e.get("wind")
        if isinstance(w, list) and len(w) >= 2: o["wind"] = [num(w[0], 0, -30, 30), num(w[1], 0, -30, 30)]
        if isinstance(e.get("times"), list): o["times"] = [num(x, 1, 0, 30) for x in e["times"][:8]]
        out.append(o)
    return out

def norm_camera(c, duration, warns):
    c = c if isinstance(c, dict) else {}; shots = c.get("shots") if isinstance(c.get("shots"), list) else []
    out = []
    for i, s in enumerate(shots[:6]):
        if not isinstance(s, dict): continue
        o = {"type": str(s.get("type", ""))[:30], "start": num(s.get("start"), 0, 0, 60), "end": num(s.get("end"), duration, 0, 60), "from": vec3(s.get("from"), [0, 3, 12])}
        if "to" in s: o["to"] = vec3(s["to"], o["from"])
        if "look_at" in s: o["look_at"] = vec3(s["look_at"], [0, 1, 0])
        if "look_at_to" in s: o["look_at_to"] = vec3(s["look_at_to"], o.get("look_at", [0, 1, 0]))
        if s.get("follow"): o["follow"] = str(s["follow"])
        ob = s.get("orbit")
        if isinstance(ob, dict): o["orbit"] = {"center": vec3(ob.get("center"), [0, 1, 0]), "radius": num(ob.get("radius"), 8, 0.5, 400), "height": num(ob.get("height"), 2, -50, 300), "start_deg": num(ob.get("start_deg"), 0, -3600, 3600), "end_deg": num(ob.get("end_deg"), 90, -3600, 3600)}
        for k in ("fov", "fov_to"):
            if k in s: o[k] = num(s[k], 50, 18, 100)
        o["ease"] = s.get("ease") if s.get("ease") in S.EASES else "inout"
        if "shake" in s: o["shake"] = num(s["shake"], 0, 0, 1)
        out.append(o)
    if not out: warns.append("camera: no usable shots, default added"); out = [{"type": "default", "start": 0, "end": duration, "from": [0, 4, 14], "look_at": [0, 1.5, 0], "ease": "inout"}]
    out.sort(key=lambda s: s["start"])
    n = len(out); cut = duration / n if n else duration
    # Make shots tile [0, duration] exactly: keep model's boundaries where sane, otherwise spread evenly.
    ok = all(out[i]["end"] > out[i]["start"] for i in range(n)) and abs(out[0]["start"]) < 0.3 and abs(out[-1]["end"] - duration) < max(0.6, duration * 0.15)
    for i, s in enumerate(out):
        if ok:
            s["start"] = 0.0 if i == 0 else out[i - 1]["end"]
            s["end"] = duration if i == n - 1 else max(s["start"] + 0.5, min(s["end"], duration - 0.5 * (n - 1 - i)))
        else: s["start"], s["end"] = round(i * cut, 3), round((i + 1) * cut, 3)
    if not ok: warns.append("camera: shot times did not cover the scene, redistributed evenly")
    return {"fov": num(c.get("fov"), 50, 18, 100), "shots": out}

def norm_overlay(o, kind, warns, errors):
    if not isinstance(o, dict): errors.append(f"renderer '{kind}' requires an 'overlay' object"); return None
    r = {}
    for k in ("title", "subtitle"):
        if o.get(k): r[k] = str(o[k])[:80]
    if kind == "infographic":
        k = o.get("kind", "bars"); r["kind"] = k if k in S.OVERLAY_KINDS["infographic"] else "bars"
        items = []
        for it in (o.get("items") or [])[:8]:
            if isinstance(it, dict) and it.get("label") is not None and isinstance(it.get("value"), (int, float)):
                d = {"label": str(it["label"])[:30], "value": float(it["value"])}
                if it.get("unit"): d["unit"] = str(it["unit"])[:12]
                if it.get("note"): d["note"] = str(it["note"])[:60]
                if it.get("color"): d["color"] = color(it["color"], "#ffe135")
                items.append(d)
        if not items: errors.append("infographic overlay needs items: [{label, value(number), unit?}]"); return None
        r["items"] = items; r["format"] = o.get("format") if o.get("format") in ("int", "compact", "percent", "decimal") else "int"
    elif kind == "timeline":
        ev = [{"when": str(e.get("when", ""))[:20], "title": str(e.get("title", ""))[:50], **({"detail": str(e["detail"])[:70]} if e.get("detail") else {})} for e in (o.get("events") or [])[:6] if isinstance(e, dict) and e.get("title")]
        if not ev: errors.append("timeline overlay needs events: [{when, title, detail?}]"); return None
        r["events"] = ev
    elif kind == "map":
        def foc(f, d=None):
            return {"lat": num(f.get("lat"), 0, -85, 85), "lon": num(f.get("lon"), 0, -180, 180), "zoom": num(f.get("zoom"), 1, 0.5, 12)} if isinstance(f, dict) and "lat" in f and "lon" in f else d
        r["focus"] = foc(o.get("focus"))
        if not r["focus"]: errors.append("map overlay needs focus: {lat, lon, zoom}"); return None
        fr = foc(o.get("from_focus"))
        if fr: r["from_focus"] = fr
        r["projection"] = "flat" if o.get("projection") == "flat" else "globe"
        r["highlight"] = [str(h)[:40] for h in (o.get("highlight") or [])[:12]]
        r["markers"] = [{"lat": num(m.get("lat"), 0, -85, 85), "lon": num(m.get("lon"), 0, -180, 180), **({"label": str(m["label"])[:30]} if m.get("label") else {})} for m in (o.get("markers") or [])[:8] if isinstance(m, dict) and "lat" in m and "lon" in m]
    return r

# ---------- numbers must come from supplied facts ----------
def numbers_in(text: str) -> set:
    out = set()
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", str(text)):
        try: out.add(float(m.replace(",", "")))
        except ValueError: pass
    return out

def numbers_ok(ctx, narration, caption, overlay) -> list:
    facts = ctx.get("facts_numbers")
    if facts is None: return []
    bad = [n for n in numbers_in(narration + " " + caption) if n not in facts and not (1900 <= n <= 2100 and False)]
    if overlay:
        for it in overlay.get("items", []):
            if it["value"] not in facts: bad.append(it["value"])
        for e in overlay.get("events", []): bad += [n for n in numbers_in(e.get("title", "") + e.get("detail", "")) if n not in facts and n > 31]
    return [f"number(s) {sorted(set(bad))} are not in the supplied facts; use only numbers from the facts" ] if bad else []

# ---------- stage-level normalisers ----------
def normalize_outline(raw, ctx) -> Out:
    errors, warns = [], []
    if not isinstance(raw, dict) or not isinstance(raw.get("scenes"), list): return None, ["reply must be an object with a 'scenes' array"], warns
    sc = raw["scenes"]
    if not (S.LIMITS["scenes_min"] <= len(sc) <= S.LIMITS["scenes_max"]): errors.append(f"need {S.LIMITS['scenes_min']}-{S.LIMITS['scenes_max']} scenes, got {len(sc)}")
    out = []
    for i, s in enumerate(sc[:S.LIMITS["scenes_max"]]):
        if not isinstance(s, dict): errors.append(f"scene {i + 1} is not an object"); continue
        nar = str(s.get("narration", "")).strip()
        if not nar: errors.append(f"scene {i + 1}: narration missing")
        if len(nar) > S.LIMITS["narration_max"]: errors.append(f"scene {i + 1}: narration too long ({len(nar)}>{S.LIMITS['narration_max']} chars)")
        cap = str(s.get("caption", "")).strip()
        if not cap: cap = " ".join(nar.split()[:5]).upper(); warns.append(f"scene {i + 1}: caption missing, derived")
        if len(cap) > S.LIMITS["caption_max"]: errors.append(f"scene {i + 1}: caption over {S.LIMITS['caption_max']} chars")
        rd = str(s.get("renderer", "cinematic3d")).lower()
        if rd not in S.RENDERERS: warns.append(f"scene {i + 1}: renderer {rd!r} -> cinematic3d"); rd = "cinematic3d"
        dur = num(s.get("duration"), 5.5, S.LIMITS["scene_dur_min"], S.LIMITS["scene_dur_max"])
        out.append({"id": f"s{i + 1}", "purpose": str(s.get("purpose", ""))[:120], "renderer": rd, "duration": round(dur, 2), "narration": nar, "caption": cap, "idea": str(s.get("idea", s.get("visual_idea", "")))[:400]})
        e = numbers_ok(ctx, nar, cap, None)
        if e: errors.append(f"scene {i + 1}: " + e[0])
    total = sum(s["duration"] for s in out)
    if total > S.LIMITS["total_max"]: errors.append(f"total duration {total:.0f}s exceeds {S.LIMITS['total_max']:.0f}s")
    if out and len(out[0]["narration"].split()) > 14: warns.append("hook narration is long (>14 words)")
    res = {"title": str(raw.get("title", "Untitled"))[:80], "genre": str(raw.get("genre", ""))[:40], "style_category": str(raw.get("style_category", ""))[:30], "visual_style": str(raw.get("visual_style", ""))[:200],
           "tone": str(raw.get("tone", ""))[:80], "logline": str(raw.get("logline", ""))[:240], "music_mood": raw.get("music_mood") if raw.get("music_mood") in S.MUSIC else "calm",
           "characters_needed": bool(raw.get("characters_needed", True)), "scenes": out}
    return res, errors, warns

def _outfit(o, warns, where):
    o = o if isinstance(o, dict) else {}
    r = {"top": color(o.get("top"), "#4f6fb0", warns, where + ".top"), "bottom": color(o.get("bottom"), "#3a3f5c", warns, where + ".bottom"), "shoes": color(o.get("shoes"), "#2a2a2a", warns, where + ".shoes")}
    if o.get("style"): r["style"] = str(o["style"]).lower() if str(o["style"]).lower() in S.OUTFIT_STYLES else "jacket"
    if o.get("accent"): r["accent"] = color(o["accent"], "#c0392b", warns, where + ".accent")
    return r

def normalize_characters(raw, ctx) -> Out:
    errors, warns = [], []
    lst = raw.get("characters") if isinstance(raw, dict) else None
    if not isinstance(lst, list): return None, ["reply must be {'characters': [...]}"], warns
    out, seen = [], set()
    for i, c in enumerate(lst[:8]):
        if not isinstance(c, dict): continue
        cid = re.sub(r"[^a-z0-9_]", "", str(c.get("id") or c.get("name") or f"c{i}").lower().replace(" ", "_")) or f"c{i}"
        if cid in seen: warns.append(f"duplicate character id {cid}"); continue
        seen.add(cid); b = c.get("body") if isinstance(c.get("body"), dict) else {}; h = c.get("hair") if isinstance(c.get("hair"), dict) else {}
        hs = str(h.get("style", "short")).lower(); hs = hs if hs in S.HAIR else "short"
        acc = [a for a in (c.get("accessories") or []) if str(a).lower() in S.ACCESSORIES]
        d = {"id": cid, "name": str(c.get("name", cid))[:30], "role": str(c.get("role", ""))[:60], "personality": str(c.get("personality", ""))[:100], "description": str(c.get("description", ""))[:240],
             "body": {"height": num(b.get("height"), 1.7, 0.6, 2.4), "build": num(b.get("build"), 1.0, 0.7, 1.5), "head": num(b.get("head"), 1.0, 0.8, 1.4), "gender_expression": b.get("gender_expression") if b.get("gender_expression") in ("masculine", "feminine", "neutral") else "neutral"},
             "skin": color(c.get("skin"), "#e0ac84", warns, cid + ".skin"), "eyes": color(c.get("eyes"), "#3a2a1a"), "hair": {"style": hs, "color": color(h.get("color"), "#2a1a10", warns, cid + ".hair")},
             "outfit": _outfit(c.get("outfit"), warns, cid + ".outfit"), "accessories": [str(a).lower() for a in acc]}
        vs = {}
        for name, v in (c.get("variants") or {}).items() if isinstance(c.get("variants"), dict) else []:
            if isinstance(v, dict):
                vo = {k: x for k, x in _outfit(v, [], "").items() if k in v}; 
                if isinstance(v.get("accessories"), list): vo["accessories"] = [str(a).lower() for a in v["accessories"] if str(a).lower() in S.ACCESSORIES]
                vs[re.sub(r"\W", "_", str(name).lower())[:20]] = vo
        d["variants"] = vs; out.append(d)
    if ctx.get("characters_needed") and not out: errors.append("at least one character is required")
    return out, errors, warns

def normalize_prefabs(raw, ctx) -> Out:
    errors, warns = [], []
    pf = raw.get("prefabs") if isinstance(raw, dict) else None
    if not isinstance(pf, dict): return None, ["reply must be {'prefabs': {name: node, ...}}"], warns
    out = {}
    for name, node in list(pf.items())[:14]:
        nm = re.sub(r"\W", "_", str(name).lower())[:30]
        c = {"prefabs": dict(out)}  # prefabs may reference earlier prefabs only
        st = {"nodes": 0}; w2, e2 = [], []
        n = norm_node(node, c, st, w2, e2, 0, f"prefab:{nm}")
        warns += w2
        if n is None or e2: warns.append(f"prefab {nm} unusable, dropped"); continue
        n.pop("repeat", None); n.pop("on_terrain", None); out[nm] = n
    return out, errors, warns

def normalize_scene(raw, ctx) -> Out:
    """ctx: outline_scene, char_ids, char_variants{id:[...]}, prefabs{name:node}, facts_numbers|None"""
    errors, warns = [], []
    if not isinstance(raw, dict): return None, ["scene must be a JSON object"], warns
    o = ctx["outline_scene"]; dur = o["duration"]; rd = o["renderer"]
    sc = {"id": o["id"], "purpose": o["purpose"], "narration": o["narration"], "caption": o["caption"], "renderer": rd, "duration": dur,
          "visual_description": str(raw.get("visual_description", o.get("idea", "")))[:400], "style": str(raw.get("style", ""))[:60]}
    pal = [color(c, None) for c in (raw.get("palette") or [])[:5]]; pal = [p for p in pal if p]
    sc["palette"] = pal or ["#202838", "#4a6fa5"]
    if raw.get("background"): sc["background"] = color(raw["background"], "#101018", warns, "background")
    if raw.get("exposure") is not None: sc["exposure"] = num(raw["exposure"], 1, 0.3, 2.5)
    if raw.get("sky"): sc["sky"] = norm_sky(raw["sky"], warns)
    f = raw.get("fog")
    if isinstance(f, dict): sc["fog"] = {"color": color(f.get("color"), "#aab4c0", warns, "fog"), **({"density": num(f["density"], 0.01, 0.0005, 0.2)} if f.get("density") else {"near": num(f.get("near"), 10, 0, 500), "far": num(f.get("far"), 120, 5, 2000)})}
    if raw.get("terrain"): t = norm_terrain(raw["terrain"], warns); sc.update({"terrain": t} if t else {})
    st = {"nodes": 0}; objs = []
    for i, n in enumerate(raw.get("objects") or []):
        x = norm_node(n, ctx, st, warns, errors, 0, f"objects[{i}]")
        if x: objs.append(x)
    if objs: sc["objects"] = objs
    chars = []
    for i, c in enumerate(raw.get("characters") or []):
        if not isinstance(c, dict): continue
        ref = c.get("ref")
        if ref not in ctx["char_ids"]: errors.append(f"characters[{i}]: unknown character ref {ref!r}; allowed: {sorted(ctx['char_ids'])}"); continue
        d = {"ref": ref, "position": vec3(c.get("position"), [0, 0, 0]), "rotation_y": num(c.get("rotation_y"), 0, -3600, 3600)}
        v = c.get("variant")
        if v:
            if v in ctx["char_variants"].get(ref, []): d["variant"] = v
            else: warns.append(f"characters[{i}]: unknown variant {v!r} for {ref}, using default outfit")
        a = c.get("action", "idle"); a = a if a in S.ACTIONS else "idle"
        if c.get("action") not in S.ACTIONS: warns.append(f"characters[{i}]: action {c.get('action')!r} not available -> idle (allowed: {S.ACTIONS})")
        d["action"] = a
        em = c.get("emotion", "neutral"); d["emotion"] = em if em in S.EMOTIONS else "neutral"
        if "scale" in c: d["scale"] = num(c["scale"], 1, 0.3, 3)
        if isinstance(c.get("actions"), list): d["actions"] = [{"from": num(x.get("from"), 0, 0, 60), "action": x["action"]} for x in c["actions"][:8] if isinstance(x, dict) and x.get("action") in S.ACTIONS]
        if isinstance(c.get("path"), list): d["path"] = [vec3(p, [0, 0, 0]) if len(p) >= 3 else [num(p[0], 0, -2000, 2000), num(p[1], 0, -2000, 2000)] for p in c["path"][:12] if isinstance(p, list) and len(p) >= 2]
        if "speed" in c: d["speed"] = num(c["speed"], 1.4, 0.1, 8)
        if isinstance(c.get("on_terrain"), bool): d["on_terrain"] = c["on_terrain"]
        if isinstance(c.get("holding"), dict):
            h = norm_node(c["holding"], ctx, {"nodes": 0}, warns, errors, 3, f"characters[{i}].holding")
            if h: d["holding"] = h
        if any(k in c for k in ("appearance", "outfit", "hair", "skin", "body")): warns.append(f"characters[{i}]: appearance overrides ignored (appearance comes from the character bible)")
        chars.append(d)
    if chars: sc["characters"] = chars
    lights = norm_lights(raw.get("lights"), warns)
    if lights: sc["lights"] = lights
    fx = norm_effects(raw.get("effects"), warns)
    if fx: sc["effects"] = fx
    sc["camera"] = norm_camera(raw.get("camera"), dur, warns)
    ids = {c["ref"] for c in chars} | {n.get("id") for n in objs if n.get("id")}
    for s in sc["camera"]["shots"]:
        if s.get("follow") and s["follow"] not in ids: warns.append(f"camera follow target {s['follow']!r} not in scene, removed"); s.pop("follow")
    if raw.get("focus") and (raw["focus"] in ids): sc["focus"] = raw["focus"]
    tr = raw.get("transition") if isinstance(raw.get("transition"), dict) else {}
    sc["transition"] = {"type": tr.get("type") if tr.get("type") in S.TRANSITIONS else "fade", "duration": num(tr.get("duration"), 0.4, 0.1, 1.2)}
    amb = raw.get("ambience"); sc["ambience"] = amb if amb in S.AMBIENCE else "none"
    sc["sfx"] = [{"type": s["type"], "at": num(s.get("at"), 0, 0, dur), "gain": num(s.get("gain"), 1, 0.1, 1.5)} for s in (raw.get("sfx") or [])[:8] if isinstance(s, dict) and s.get("type") in S.SFX]
    if rd != "cinematic3d":
        ov = norm_overlay(raw.get("overlay"), "infographic" if rd == "infographic" else rd, warns, errors)
        if ov: sc["overlay"] = ov; e = numbers_ok(ctx, "", "", ov); errors += e
    else:
        if not (sc.get("terrain") or sc.get("objects") or sc.get("characters")): errors.append("empty scene: a cinematic3d scene needs terrain, objects or characters")
    e = numbers_ok(ctx, sc["narration"], sc["caption"], None); errors += e
    return sc, errors, warns
