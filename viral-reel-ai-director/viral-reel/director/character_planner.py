from generation import log as L
from generation.retry import structured_call, PlanError
from generation.validation import normalize_characters
from . import prompts as P

def plan_characters(client, outline):
    if not outline.get("characters_needed"):
        L.log("characters", "story needs no characters - skipping"); return []
    ctx = {"characters_needed": True}
    try:
        chars, _ = structured_call(client, "characters", [{"role": "user", "content": P.characters_prompt(outline)}], lambda raw: normalize_characters(raw, ctx), attempts=3)
    except PlanError as e:
        L.warn("characters", f"{e}; continuing WITHOUT characters (scenes that reference people will be repaired or replaced by fallbacks)"); return []
    for c in chars: L.log("characters", f"  {c['id']}: {c['name']} - {c['role']} | hair {c['hair']['style']} {c['hair']['color']} | outfit {c['outfit'].get('style', '?')} {c['outfit']['top']} | accessories {c['accessories']} | variants {list(c['variants'])}")
    return chars
