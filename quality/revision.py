from typing import Any, Dict, List
from generation.ollama_client import OllamaClient
from director.scene_planner import design_scene


def revise_weak_scenes(
    client: OllamaClient,
    plan: Dict[str, Any],
    issues: List[str],
    max_revisions: int = 2,
) -> Dict[str, Any]:
    """Ask the local director to regenerate scenes flagged by quality checks."""
    if not issues:
        return plan
    flagged_ids = set()
    for msg in issues:
        prefix = msg.split(":", 1)[0].split(".", 1)[0].strip()
        if prefix:
            flagged_ids.add(prefix)

    scenes = plan.get("scenes", [])
    revised = 0
    for i, scene in enumerate(scenes):
        if scene.get("id") in flagged_ids and revised < max_revisions:
            prev = scenes[i - 1] if i > 0 else None
            print(f"[revision] regenerating {scene.get('id')} due to QC issues")
            scenes[i] = design_scene(client, scene, plan, plan.get("characters", []), prev)
            revised += 1
    plan["scenes"] = scenes
    return plan
