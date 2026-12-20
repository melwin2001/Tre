"""AI revision: send the scene + concrete problems back to the director; accept the result only if it validates."""
from director import prompts as P
from director.scene_planner import scene_ctx
from generation import log as L
from generation.retry import structured_call, PlanError
from generation.validation import normalize_scene
from quality import scene_checks as C

def revise(client, outline, scene, issues, chars, prefabs, facts_numbers):
    osc = dict(next(s for s in outline["scenes"] if s["id"] == scene["id"])); osc["duration"] = scene["duration"]; ctx = scene_ctx(outline, osc, chars, prefabs, facts_numbers)
    msgs = [{"role": "user", "content": P.revise_prompt(outline, osc, scene, issues, chars, prefabs)}]
    try:
        new, _ = structured_call(client, f"revise {scene['id']}", msgs, lambda raw: normalize_scene(raw, ctx), attempts=2)
    except PlanError as e:
        L.warn("revise", f"{e}; keeping previous version of {scene['id']}"); return scene, False
    if new == scene: L.warn("revise", f"{scene['id']}: the model returned the scene unchanged; not counted as progress"); return scene, False
    for f in C.fix_map_names(new): L.log("revise", f"{scene['id']}: {f}")
    before = sum(i["severity"] == "error" for i in C.check_scene(scene)); after = sum(i["severity"] == "error" for i in C.check_scene(new))
    if after > before: L.warn("revise", f"{scene['id']}: revision has MORE static errors ({after} vs {before}); keeping previous version"); return scene, False
    L.log("revise", f"{scene['id']}: revision accepted (static errors {before} -> {after})"); return new, True
