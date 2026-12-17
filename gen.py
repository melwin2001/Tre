import json
import os
import sys

from generation.ollama_client import OllamaClient
from director.story_planner import plan_story
from director.character_planner import plan_characters
from director.scene_planner import design_scene
from director.continuity import enforce_continuity
from quality.scene_checks import audit_plan
from quality.revision import revise_weak_scenes
from audio.narration import generate_narration_files


def main() -> None:
    topic = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("TOPIC", "")).strip()
    if not topic:
        topic = "Four friends living in the hills and discovering a hidden valley during a storm"
    facts = os.environ.get("FACTS", "").strip()
    story = os.environ.get("STORY", "").strip()
    enable_audio = os.environ.get("ENABLE_AUDIO", "0") == "1"

    client = OllamaClient()
    if not client.is_available():
        sys.exit(
            f"Ollama is not reachable at {client.base_url}. "
            "Start Ollama with `ollama serve` and ensure `gpt-oss:20b` is pulled."
        )

    print(f"[gen] Directing video for topic: {topic!r} using {client.model}")
    outline = plan_story(client, topic=topic, facts=facts, story=story)
    characters = plan_characters(client, topic=topic, outline=outline)

    designed_scenes = []
    prev_scene = None
    for scene in outline.get("scenes", []):
        print(f"[gen] Designing {scene.get('id')} ({scene.get('renderer')})...")
        full_scene = design_scene(client, scene, outline, characters, prev_scene)
        designed_scenes.append(full_scene)
        prev_scene = full_scene

    plan = {
        "title": outline.get("title", topic),
        "genre": outline.get("genre", "story"),
        "style": outline.get("style", "stylized 3d"),
        "hook": outline.get("hook", ""),
        "colorPalette": outline.get("colorPalette", []),
        "characters": characters,
        "scenes": designed_scenes,
    }
    plan = enforce_continuity(plan)

    issues = audit_plan(plan)
    if issues:
        print(f"[qc] Found {len(issues)} issue(s): {issues}")
        plan = revise_weak_scenes(client, plan, issues, max_revisions=2)
        plan = enforce_continuity(plan)

    with open("story.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
    print(f"[gen] Saved story.json with {len(plan['scenes'])} scenes.")

    if enable_audio:
        generate_narration_files(plan)


if __name__ == "__main__":
    main()
