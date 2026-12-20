"""Quality-control loop: static checks -> real preview frames -> (optional) vision model -> AI revision -> re-check. Bounded rounds."""
import json
from generation import log as L
from generation.ollama_client import unload
from quality import scene_checks as C, preview as PV, revision as R

REVISABLE_WARN = {"sparse", "unlit", "repetitive", "character_out_of_frame", "no_subject", "subject_tiny", "vision", "subject_occluded"}

def run(client, story, outline, chars, prefabs, facts_numbers, rounds, previews, per_scene, save, work_dir):
    scenes = story["scenes"]; report = {"rounds": []}; only = None
    for rnd in range(1, rounds + 1):
        L.log("qc", f"===== QC round {rnd}/{rounds} =====")
        for s in scenes:
            for f in C.fix_map_names(s): L.log("qc", f"{s['id']}: auto-fix: {f}")
        issues = C.check_story(story)
        if previews:
            save(); unload(client)
            try: issues += PV.review(story, client, f"{work_dir}/previews/round{rnd}", per_scene, only)
            except Exception as e: L.warn("qc", f"preview rendering failed: {e}; continuing with static checks only"); previews = False
        for i in issues: (L.warn if i["severity"] == "error" else L.log)("qc", f"{i['scene']} [{i['severity']}/{i['code']}] {i['message']}")
        bad = {}
        for i in issues:
            if i["scene"] != "*" and (i["severity"] == "error" or i["code"] in REVISABLE_WARN): bad.setdefault(i["scene"], []).append(i["message"])
        report["rounds"].append({"round": rnd, "issues": issues, "revising": list(bad)})
        if not bad: L.log("qc", "no revisable problems left"); break
        changed = []
        for sid, msgs in bad.items():
            idx = next(k for k, s in enumerate(scenes) if s["id"] == sid)
            L.log("qc", f"revising {sid}: {len(msgs)} problem(s)")
            new, ok = R.revise(client, outline, scenes[idx], msgs, chars, prefabs, facts_numbers)
            if ok: scenes[idx] = new; changed.append(sid)
        only = set(changed)
        if not changed: L.log("qc", "no revision accepted; stopping loop"); break
    report["final_issues"] = C.check_story(story)
    L.log("qc", f"finished: {sum(i['severity'] == 'error' for i in report['final_issues'])} errors, {sum(i['severity'] == 'warn' for i in report['final_issues'])} warnings remain (static)")
    json.dump(report, open(f"{work_dir}/quality_report.json", "w"), indent=1)
    return report
