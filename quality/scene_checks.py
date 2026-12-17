from typing import Any, Dict, List
from generation.validation import validate_story_plan


def audit_plan(plan: Dict[str, Any]) -> List[str]:
    """Run automated structural, continuity, and camera checks."""
    _, issues = validate_story_plan(plan)
    scenes = plan.get("scenes", [])
    for i in range(1, len(scenes)):
        prev, curr = scenes[i - 1], scenes[i]
        if (
            prev.get("renderer") == curr.get("renderer")
            and prev.get("environment", {}).get("skyTop") == curr.get("environment", {}).get("skyTop")
            and prev.get("camera", {}).get("shot") == curr.get("camera", {}).get("shot")
        ):
            issues.append(f"{curr.get('id')}: visually repetitive compared to {prev.get('id')}")
    return issues
