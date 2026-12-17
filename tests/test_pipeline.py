import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from director.story_planner import plan_story
from director.character_planner import plan_characters
from director.scene_planner import design_scene
from director.continuity import enforce_continuity
from generation.validation import validate_story_plan
from quality.scene_checks import audit_plan
from quality.revision import revise_weak_scenes


class MockOllamaClient:
    """Deterministic mock for offline testing of the full director pipeline."""

    def __init__(self) -> None:
        self.calls = 0

    def chat_json(self, messages, schema=None, think="low", temperature=0.7):
        self.calls += 1
        user_msg = messages[-1]["content"]
        if "Create a compelling 9:16 short video plan" in user_msg:
            return {
                "title": "World's Largest Prison",
                "genre": "documentary",
                "style": "architectural 3d",
                "hook": "Inside the largest prison complex ever built.",
                "colorPalette": ["#0f172a", "#334155", "#f59e0b"],
                "scenes": [
                    {
                        "id": "scene_1",
                        "purpose": "hook",
                        "narration": "From above, it looks like a fortified city.",
                        "caption": "A fortified city built to hold thousands.",
                        "visualDescription": "Aerial reveal of massive concrete blocks.",
                        "renderer": "EnvironmentScene",
                        "durationSeconds": 4,
                        "transition": "fade",
                        "soundEffects": ["wind"],
                    },
                    {
                        "id": "scene_2",
                        "purpose": "data",
                        "narration": "Its capacity dwarfs almost every facility on Earth.",
                        "caption": "Capacity compared to major facilities.",
                        "visualDescription": "3D-styled animated bar chart.",
                        "renderer": "InfographicScene",
                        "durationSeconds": 4,
                        "transition": "cut",
                        "soundEffects": [],
                    },
                ],
            }
        if "Design the recurring characters" in user_msg:
            return {"characters": []}
        return {
            "id": "scene_1",
            "visualStyle": "documentary",
            "environment": {"skyTop": "#0f172a", "skyBottom": "#334155", "groundColor": "#475569"},
            "lighting": {"sunColor": "#ffffff", "sunIntensity": 2.0, "sunPosition": [8, 14, 6]},
            "camera": {
                "shot": "aerial",
                "movement": "dolly",
                "startPosition": [0, 12, 18],
                "endPosition": [2, 8, 12],
                "lookAt": [0, 1, 0],
                "fov": 45,
            },
            "objects": [
                {"name": "blocks", "type": "building", "position": [0, 0, -2], "count": 6, "spread": [12, 0, 8]}
            ],
            "characters": [],
            "dataViz": {
                "title": "Prison Capacity",
                "unit": "inmates",
                "items": [{"label": "Facility A", "value": 40000, "color": "#f59e0b"}],
            },
        }


class PipelineTest(unittest.TestCase):
    def test_end_to_end_pipeline(self) -> None:
        client = MockOllamaClient()
        outline = plan_story(client, topic="World's largest prison")
        chars = plan_characters(client, topic="World's largest prison", outline=outline)
        scenes = []
        prev = None
        for s in outline["scenes"]:
            designed = design_scene(client, s, outline, chars, prev)
            scenes.append(designed)
            prev = designed

        plan = {**outline, "characters": chars, "scenes": scenes}
        plan = enforce_continuity(plan)
        ok, errs = validate_story_plan(plan)
        self.assertTrue(ok, f"Validation failed: {errs}")

        issues = audit_plan(plan)
        plan = revise_weak_scenes(client, plan, issues, max_revisions=1)
        self.assertEqual(len(plan["scenes"]), 2)

    def test_sample_story_json_is_valid(self) -> None:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "story.json"), "r", encoding="utf-8") as f:
            sample = json.load(f)
        ok, errs = validate_story_plan(sample)
        self.assertTrue(ok, f"Sample story.json invalid: {errs}")


if __name__ == "__main__":
    unittest.main()
