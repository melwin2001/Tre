from typing import Any, Dict, List, Optional
from generation.ollama_client import OllamaClient
from generation.schema import SCENE_DESIGN_SCHEMA
from generation.retry import run_with_retry
from generation.validation import sanitize_scene
from director.prompts import DIRECTOR_SYSTEM_PROMPT, scene_design_prompt


def design_scene(
    client: OllamaClient,
    scene: Dict[str, Any],
    outline: Dict[str, Any],
    characters: List[Dict[str, Any]],
    prev_scene: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    prompt = scene_design_prompt(scene, outline, characters, prev_scene)

    def _call(_attempt: int) -> Dict[str, Any]:
        design = client.chat_json(
            messages=[
                {"role": "system", "content": DIRECTOR_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            schema=SCENE_DESIGN_SCHEMA,
            temperature=0.7,
        )
        merged = {**scene, **design, "id": scene["id"]}
        return sanitize_scene(merged)

    return run_with_retry(_call, attempts=3, label=f"scene_planner:{scene.get('id')}")
