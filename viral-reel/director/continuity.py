"""Character & prop continuity. Appearance can only come from the character bible (scenes may only reference ids/variants), so continuity is
guaranteed by construction; this module additionally audits it and stores fingerprints so the final story.json can be verified."""
import hashlib, json
from generation import log as L

def fingerprint(c) -> str: return hashlib.sha1(json.dumps(c, sort_keys=True).encode()).hexdigest()[:10]

def enforce(scenes, chars):
    used = {c["id"]: [] for c in chars}; issues = []
    for sc in scenes:
        seen = set()
        for ch in list(sc.get("characters", [])):
            if ch["ref"] in seen: sc["characters"].remove(ch); issues.append(f"{sc['id']}: duplicate character {ch['ref']} removed"); continue
            seen.add(ch["ref"]); used[ch["ref"]].append(sc["id"])
    for cid, where in used.items(): L.log("continuity", f"  {cid}: appears in {where or 'NO scenes'}")
    for cid, where in used.items():
        if not where: issues.append(f"character {cid} is designed but never appears")
    for i in issues: L.warn("continuity", i)
    return {"fingerprints": {c["id"]: fingerprint(c) for c in chars}, "usage": used, "issues": issues}

def verify(story) -> list[str]:
    errs = []; fp = story.get("continuity", {}).get("fingerprints", {}); ids = {c["id"] for c in story["characters"]}
    for c in story["characters"]:
        if fp.get(c["id"]) and fp[c["id"]] != fingerprint(c): errs.append(f"character {c['id']} changed after design")
    for sc in story["scenes"]:
        for ch in sc.get("characters", []):
            if ch["ref"] not in ids: errs.append(f"{sc['id']}: unknown character {ch['ref']}")
    return errs
