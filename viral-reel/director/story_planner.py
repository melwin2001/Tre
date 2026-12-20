from generation import log as L
from generation.retry import structured_call
from generation.validation import normalize_outline
from . import prompts as P

def plan_story(client, topic, facts, story, facts_numbers):
    ctx = {"facts_numbers": facts_numbers}
    outline, _ = structured_call(client, "story", [{"role": "user", "content": P.story_prompt(topic, facts, story)}], lambda raw: normalize_outline(raw, ctx), attempts=4)
    L.log("story", f"'{outline['title']}' | {outline['genre']} | {outline['style_category']} | {len(outline['scenes'])} scenes, {sum(s['duration'] for s in outline['scenes']):.1f}s | music: {outline['music_mood']}")
    for s in outline["scenes"]: L.log("story", f"  {s['id']} [{s['renderer']:11}] {s['duration']:>4}s  \"{s['narration']}\"  ({s['caption']})")
    return outline
