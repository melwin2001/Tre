from typing import Any, Dict, List
from generation.ollama_client import OllamaClient
from generation.schema import CHARACTER_SHEET_SCHEMA
from generation.retry import run_with_retry
from director.prompts import DIRECTOR_SYSTEM_PROMPT, character_design_prompt


def plan_characters(client: OllamaClient, topic: str, outline: Dict[str, Any]) -> List[Dict[str, Any]]:
    prompt = character_design_prompt(topic=topic, outline=outline)

    def _call(_attempt: int) -> List[Dict[str, Any]]:
        result = client.chat_json(
            messages=[
                {"role": "system", "content": DIRECTOR_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            schema=CHARACTER_SHEET_SCHEMA,
            temperature=0.6,
        )
        return result.get("characters", [])

    return run_with_retry(_call, attempts=2, label="character_planner")
