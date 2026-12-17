from typing import Any, Dict, List, Tuple

VALID_PART_SHAPES = {
    "box", "sphere", "cylinder", "cone", "torus", "capsule",
    "plane", "octahedron", "icosahedron",
}

VALID_OBJECT_TYPES = VALID_PART_SHAPES | {
    "composite", "tree", "mountain", "building", "cabin",
    "campfire", "water", "rock", "cloud", "lantern",
    "table", "chair", "bridge",
}

VALID_RENDERERS = {
    "Cinematic3D", "CharacterScene", "EnvironmentScene",
    "InfographicScene", "MapScene", "TimelineScene",
}


def _is_vec3(v: Any) -> bool:
    return isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v)


def _sanitize_parts(parts: Any) -> List[Dict[str, Any]]:
    if not isinstance(parts, list):
        return []
    safe = []
    for p in parts[:40]:
        if not isinstance(p, dict):
            continue
        shape = p.get("shape", "box")
        if shape not in VALID_PART_SHAPES:
            shape = "box"
        pos = p.get("position", [0, 0, 0])
        if not _is_vec3(pos):
            pos = [0, 0, 0]
        safe.append({**p, "shape": shape, "position": [float(x) for x in pos]})
    return safe


def validate_story_plan(plan: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    scenes = plan.get("scenes", [])
    if not isinstance(scenes, list) or len(scenes) < 1:
        return False, ["Plan has no scenes"]

    known_chars = {c.get("id") for c in plan.get("characters", []) if isinstance(c, dict) and c.get("id")}

    for idx, scene in enumerate(scenes):
        sid = scene.get("id", f"scene_{idx+1}")
        renderer = scene.get("renderer", "Cinematic3D")
        if renderer not in VALID_RENDERERS:
            errors.append(f"{sid}: invalid renderer {renderer!r}")

        dur = scene.get("durationSeconds", 3.0)
        if not isinstance(dur, (int, float)) or dur <= 0 or dur > 20:
            errors.append(f"{sid}: invalid durationSeconds {dur!r}")

        objs = scene.get("objects", [])
        if renderer in {"Cinematic3D", "EnvironmentScene"} and len(objs) == 0:
            errors.append(f"{sid}: empty scene (no 3D objects)")

        for oi, obj in enumerate(objs):
            t = obj.get("type")
            if t not in VALID_OBJECT_TYPES:
                errors.append(f"{sid}.objects[{oi}]: unknown type {t!r}")
            if not _is_vec3(obj.get("position")):
                errors.append(f"{sid}.objects[{oi}]: invalid position {obj.get('position')!r}")
            if t == "composite" and not obj.get("parts"):
                errors.append(f"{sid}.objects[{oi}]: composite object has no parts")

        cam = scene.get("camera", {})
        if cam:
            for key in ("startPosition", "endPosition", "lookAt"):
                if key in cam and not _is_vec3(cam[key]):
                    errors.append(f"{sid}.camera.{key}: invalid vec3")

        for ch in scene.get("characters", []):
            cid = ch.get("id")
            if known_chars and cid not in known_chars:
                errors.append(f"{sid}: unknown character reference {cid!r}")

    return len(errors) == 0, errors


def sanitize_scene(scene: Dict[str, Any]) -> Dict[str, Any]:
    """Clamp unsafe values so Remotion/Three.js renders reliably."""
    out = dict(scene)
    out["durationSeconds"] = float(max(2.0, min(12.0, out.get("durationSeconds", 4.0))))
    if out.get("renderer") not in VALID_RENDERERS:
        out["renderer"] = "Cinematic3D"

    safe_objects = []
    for obj in out.get("objects", [])[:80]:
        if not isinstance(obj, dict):
            continue
        t = obj.get("type", "box")
        if t not in VALID_OBJECT_TYPES:
            t = "box"
        pos = obj.get("position", [0, 0, 0])
        if not _is_vec3(pos):
            pos = [0, 0, 0]
        clean = {**obj, "type": t, "position": [float(x) for x in pos]}
        if t == "composite":
            clean["parts"] = _sanitize_parts(obj.get("parts", []))
        if "count" in clean:
            clean["count"] = int(max(1, min(120, clean["count"])))
        safe_objects.append(clean)
    out["objects"] = safe_objects
    return out
