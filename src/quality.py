"""Deterministic checks. Each returns a list of problems (empty = passed)."""
import re

BANNED = ("did you know", "in this video", "let's dive", "fascinating", "buckle up", "stay tuned")

def script_problems(story, words, per):
    out = []; texts = [s.get("narration", "").strip() for s in story["scenes"]]
    count = sum(len(t.split()) for t in texts)
    if not words*.8 <= count <= words*1.12: out.append(f"narration is {count} words; it must be about {words}")
    for i, t in enumerate(texts):
        if len(t.split()) < 4: out.append(f"scene {i+1} narration is almost empty")
        if len(t.split()) > per*1.5: out.append(f"scene {i+1} is too long ({len(t.split())} words, target {per})")
        out += [f"scene {i+1} uses the filler phrase '{b}'" for b in BANNED if b in t.lower()]
    if texts and len(re.split(r"[.!?]", texts[0])[0].split()) > 14: out.append("the opening sentence must be under 12 words")
    if len(set(t.lower() for t in texts)) < len(texts): out.append("two scenes repeat the same narration")
    return out

def trim(story, per):
    """Last resort so speech always fits: drop trailing sentences, then words."""
    for s in story["scenes"]:
        parts = re.split(r"(?<=[.!?])\s+", s["narration"].strip())
        while len(parts) > 1 and len(" ".join(parts).split()) > per*1.25: parts.pop()
        w = " ".join(parts).split()
        s["narration"] = " ".join(w) if len(w) <= per*1.4 else " ".join(w[:int(per*1.4)]).rstrip(",;:") + "."

def stage_problems(v):
    if not (v.get("actors") or v.get("crowds") or v.get("props") or v.get("landmarks")):
        return ["the scene is empty: add actors, crowds, props or landmarks that show the narration"]
    return []

def model_problems(parts):
    """A designed object needs enough parts, and they must touch."""
    if len(parts) < 3: return ["use at least 3 parts"]
    def bounds(p):
        s = [abs(float(x)) for x in p["size"]]
        if any(p.get("rot") or []): s = [max(s)]*3
        return [(float(c)-d/2-.12, float(c)+d/2+.12) for c, d in zip(p["pos"], s)]
    b = [bounds(p) for p in parts]; seen = {0}; todo = [0]
    while todo:
        i = todo.pop()
        for j in range(len(b)):
            if j not in seen and all(b[i][k][0] <= b[j][k][1] and b[j][k][0] <= b[i][k][1] for k in range(3)):
                seen.add(j); todo.append(j)
    out = [] if len(seen) == len(b) else [f"{len(b)-len(seen)} parts float in mid-air; every part must touch another"]
    if len({p.get("color") for p in parts}) < 2: out.append("use at least 2 colours")
    return out
