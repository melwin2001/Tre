import json
from generation import log as L
from generation.retry import structured_call, PlanError
from generation.validation import normalize_prefabs, normalize_scene
from . import prompts as P

def plan_prefabs(client, outline, chars):
    try:
        pf, _ = structured_call(client, "prefabs", [{"role": "user", "content": P.prefabs_prompt(outline, chars)}], lambda raw: normalize_prefabs(raw, {}), attempts=3)
    except PlanError as e:
        L.warn("prefabs", f"{e}; continuing without shared prefabs (scenes can still build everything inline)"); pf = {}
    for k, v in pf.items(): L.log("prefabs", f"  {k}: {v['shape']} with {len(v.get('children', []))} parts")
    return pf

def scene_ctx(outline, scene, chars, prefabs, facts_numbers):
    return {"outline_scene": scene, "char_ids": {c["id"] for c in chars}, "char_variants": {c["id"]: list(c["variants"]) for c in chars}, "prefabs": prefabs, "facts_numbers": facts_numbers}

def summarize(sc):
    if not sc: return ""
    sky = sc.get("sky") or {}
    return json.dumps({"renderer": sc["renderer"], "style": sc.get("style"), "palette": sc.get("palette"), "sky": [sky.get("top"), sky.get("bottom")] if sky else None, "has_terrain": bool(sc.get("terrain")),
                       "effects": [e["type"] for e in sc.get("effects", [])], "camera": [s.get("type") for s in sc["camera"]["shots"]], "characters": [c["ref"] + ":" + c["action"] for c in sc.get("characters", [])]})

def fallback_scene(outline, scene, chars, idx):
    """Valid, simple, always-renderable scene used only if the model repeatedly fails. Flagged so it is visible in the logs and report."""
    pal = ["#3b5b8a", "#e0b070", "#4f7d3a"]
    n = len(chars)
    sc = {"id": scene["id"], "purpose": scene["purpose"], "narration": scene["narration"], "caption": scene["caption"], "renderer": "cinematic3d", "duration": scene["duration"], "visual_description": "FALLBACK scene: " + scene["idea"],
          "style": "fallback", "palette": pal, "sky": {"top": pal[0], "bottom": "#f2dcc0", "sun": {"azimuth": 40 + idx * 50, "elevation": 35, "color": "#fff0d0", "intensity": 2.4, "size": 90}, "clouds": {"count": 8, "height": 70, "opacity": 0.8, "area": 300}},
          "fog": {"color": "#e6dccb", "near": 40, "far": 250}, "terrain": {"size": [200, 200], "resolution": 70, "seed": idx + 3, "height": 5, "frequency": 0.04, "octaves": 4, "base_color": pal[2]},
          "objects": [{"shape": "cone", "size": [1.2, 3], "material": {"color": "#2f6b3a", "flat": True}, "position": [0, 1.5, 0], "on_terrain": True, "repeat": {"count": 60, "layout": "scatter", "area": [120, 120], "seed": idx, "scale_jitter": [0.7, 1.6], "on_terrain": True, "avoid": {"center": [0, 0], "radius": 10}}}],
          "characters": [{"ref": c["id"], "position": [(i - (n - 1) / 2) * 1.6, 0, 0], "rotation_y": 0, "action": "idle", "emotion": "neutral"} for i, c in enumerate(chars[:4])],
          "camera": {"fov": 50, "shots": [{"type": "orbit", "start": 0, "end": scene["duration"], "from": [0, 3, 14], "look_at": [0, 1.2, 0], "orbit": {"center": [0, 1.2, 0], "radius": 12 + n, "height": 3, "start_deg": 60, "end_deg": 120}, "ease": "inout"}]},
          "transition": {"type": "fade", "duration": 0.4}, "ambience": "wind", "sfx": [], "fallback": True}
    if not chars:  # still not empty without characters
        sc["objects"].append({"shape": "box", "size": [4, 3, 4], "material": {"color": "#c9b79c"}, "position": [0, 1.5, 0], "on_terrain": True})
    return sc

def plan_scenes(client, outline, chars, prefabs, facts, facts_numbers):
    scenes, prev = [], None
    for i, s in enumerate(outline["scenes"]):
        L.log("scene", f"--- designing {s['id']} ({i + 1}/{len(outline['scenes'])}) [{s['renderer']}] {s['idea'][:120]}")
        ctx = scene_ctx(outline, s, chars, prefabs, facts_numbers)
        try:
            sc, warns = structured_call(client, f"scene {s['id']}", [{"role": "user", "content": P.scene_prompt(outline, s, i, chars, prefabs, summarize(prev), facts)}], lambda raw: normalize_scene(raw, ctx), attempts=3)
        except PlanError as e:
            L.warn("scene", f"{e}; USING FALLBACK SCENE for {s['id']}"); sc = fallback_scene(outline, s, chars, i)
        L.log("scene", f"{s['id']} designed: {len(sc.get('objects', []))} top-level nodes, {len(sc.get('characters', []))} characters, {len(sc.get('effects', []))} effects, {len(sc['camera']['shots'])} shots ({[x['type'] for x in sc['camera']['shots']]}), terrain={bool(sc.get('terrain'))}")
        scenes.append(sc); prev = sc
    return scenes
