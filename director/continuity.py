from typing import Any, Dict, List


def enforce_continuity(plan: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure character IDs match the master character sheet and adjacent shots vary."""
    characters = plan.get("characters", [])
    char_map = {c["id"]: c for c in characters if "id" in c}
    scenes: List[Dict[str, Any]] = plan.get("scenes", [])

    for i, scene in enumerate(scenes):
        # Ensure character references resolve
        valid_chars = []
        for ch in scene.get("characters", []):
            cid = ch.get("id")
            if cid in char_map:
                valid_chars.append(ch)
            elif characters:
                # Remap cleanly to first known character if model drifted
                valid_chars.append({**ch, "id": characters[0]["id"]})
        scene["characters"] = valid_chars

        # Prevent identical consecutive camera start positions
        if i > 0:
            prev_cam = scenes[i - 1].get("camera", {})
            cam = scene.get("camera", {})
            if cam and prev_cam and cam.get("startPosition") == prev_cam.get("startPosition"):
                sp = list(cam.get("startPosition", [0, 3, 12]))
                sp[0] = sp[0] + (3.0 if i % 2 == 0 else -3.0)
                cam["startPosition"] = sp
                scene["camera"] = cam

    plan["scenes"] = scenes
    return plan
