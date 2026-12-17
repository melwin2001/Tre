from typing import Dict, Any
from generation.ollama_client import OllamaClient
from generation.schema import STORY_OUTLINE_SCHEMA
from generation.retry import run_with_retry
from director.prompts import DIRECTOR_SYSTEM_PROMPT, story_outline_prompt


def plan_story(client: OllamaClient, topic: str, facts: str = "", story: str = "") -> Dict[str, Any]:
    prompt = story_outline_prompt(topic=topic, facts=facts, story=story)

    def _call(_attempt: int) -> Dict[str, Any]:
        return client.chat_json(
            messages=[
                {"role": "system", "content": DIRECTOR_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            schema=STORY_OUTLINE_SCHEMA,
            temperature=0.75,
        )

    return run_with_retry(_call, attempts=3, label="story_planner")
