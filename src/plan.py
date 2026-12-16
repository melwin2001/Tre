"""Stage 1: any topic -> storyboard.json, with scored retries. Everything is logged."""
import argparse, json, os, random, time
from schema import *
from quality import *
from log import log

SYSTEM = ("You are an award-winning writer and director of vertical short videos. Write like a great storyteller talking to one person: "
          "short sentences, concrete nouns, strong verbs, real specifics only when you are sure they are true. No filler. "
          "Never invent facts about real people or events. Output only JSON.")
SEED = [0]

def ask(llm, system, user, schema, temp=0.6, label="ask"):
    for attempt in range(3):
        SEED[0] += 1
        log(f"--- PROMPT [{label}] ---\n{user}")
        r = llm.create_chat_completion(
            messages=[{"role":"system","content":system},{"role":"user","content":user+" /no_think"}],
            response_format={"type":"json_object","schema":schema}, temperature=temp, max_tokens=3500, seed=SEED[0])
        text = r["choices"][0]["message"]["content"]; log(f"--- REPLY [{label}] ---\n{text}")
        try: return json.loads(text)
        except json.JSONDecodeError as e: log("bad JSON, retrying:", e)
    raise RuntimeError(f"model failed to return valid JSON for {label}")

def write_script(llm, topic, extra, n, words, per, rounds, target, deadline):
    """Draft, judge, rewrite; keep the best version seen."""
    brief = f"""Topic: {topic}
Extra instructions: {extra or 'none'}
Write exactly {n} scenes, about {per} words of spoken narration each ({words} words total). Scene 1 opens with a surprising fact, a threat or an open question in under 12 words.
Each later scene adds one NEW piece of information and follows from the one before. The last scene answers the opening question with a memorable line.
title: at most 5 words.
'visual' says what is on screen: place, who, what they do, key objects.
characters: the cast THIS topic needs (people, children, robots, animals or creatures). kind 'creature' is for any non-human-shaped being.
Give each a distinct look. accessories are named items they wear or hold (e.g. 'stethoscope' on torso). Colors are #rrggbb."""
    schema = STORY_SCHEMA(n); story = ask(llm, SYSTEM, brief, schema, .7, "draft"); best = None
    for r in range(1, rounds+1):
        probs = script_problems(story, words, per)
        judge = ask(llm, "You are a harsh, honest short-video critic. Output only JSON.",
                    f"Topic: {topic}\nScore this script 1-10 on each item (10 is rare) and list concrete fixes.\n{json.dumps(story)}", CRITIC_SCHEMA, .2, f"critic {r}")
        score = sum(clamp(judge.get(k), 1, 10, 5) for k in SCORES)/len(SCORES)
        rank = (-len(probs), score)
        log(f"ROUND {r}/{rounds}: score {score:.1f}/10, {len(probs)} rule problems {probs}")
        if best is None or rank > best[0]: best = (rank, story)
        if not probs and score >= target: log("script passed"); break
        if r == rounds or time.time() > deadline: log("retry limit reached; keeping the best version"); break
        story = ask(llm, SYSTEM, f"""{brief}
Here is the current script:
{json.dumps(best[1])}
Fix every one of these problems: {probs + [str(judge.get('fixes',''))]}
Return the whole improved JSON.""", schema, .6, f"rewrite {r}")
    trim(best[1], per)
    return best[1]

def stage(llm, topic, story, i, n, tries):
    sc = story["scenes"][i]; cids = [c["id"] for c in story["characters"]]
    base = f"""Topic: {topic}. Title: {story['title']}. Scene {i+1} of {n}.
Narration: {sc['narration']}
Visual idea: {sc['visual']}
Cast: {json.dumps({c['id']:c.get('description','') for c in story['characters']})}
Design the whole world for this one moment. List ONLY things that belong to this topic.
sky_top, sky_horizon, ground_color, wall_color: a colour palette that fits the place and mood.
landmarks: 1-4 big things that make the place recognisable (e.g. 'pyramid', 'volcano', 'castle tower'), height in metres (a person is 2).
props: smaller objects, named in plain English. crowds: groups of people by role. clutter: one small thing scattered on the ground, or empty.
place is 'custom' unless the scene is in outer space, on open sea or inside a body."""
    feedback = ""
    for t in range(tries):
        v = ask(llm, SYSTEM, base+feedback, SCENE_SCHEMA(cids), .3+.15*t, f"scene {i+1} try {t+1}")
        probs = stage_problems(v)
        if not probs: break
        log("scene rejected:", probs); feedback = f"\nYour last answer was rejected: {probs}"
    return v

def design(llm, topic, name, tries):
    base = f"""Model one '{name}' (topic: {topic}) from simple shapes so it is instantly recognisable.
y is up, the object stands on y=0, it faces +z, and is about 2 units in its largest dimension. pos is the CENTRE of each part,
size is its full [width, height, depth], rot is in radians. Parts must touch each other. Use realistic colours (#rrggbb).
Example, a table: top box pos [0,1,0] size [2,0.12,1.2]; four legs, box size [0.12,1,0.12] at pos [+-0.9,0.5,+-0.5]."""
    best, feedback = None, ""
    for t in range(tries):
        try: parts = ask(llm, "You are a low-poly 3D modeller. Output only JSON.", base+feedback, ASSET_SCHEMA, .4+.1*t, f"model '{name}' try {t+1}")["parts"]
        except (RuntimeError, KeyError) as e: log("design failed:", e); continue
        probs = model_problems(parts)
        if best is None or len(probs) < best[0]: best = (len(probs), parts)
        if not probs: break
        log(f"model '{name}' rejected:", probs); feedback = f"\nYour last model was rejected: {probs}"
    return best and best[1]

def plan(llm, topic, duration, extra="", rounds=5, target=8.0, minutes=180, seed=None):
    SEED[0] = seed if seed is not None else random.randrange(1, 10**6)
    n = {30:6, 45:8, 60:10}[duration]; words = int(duration*2.3); per = words//n
    deadline = time.time() + minutes*60
    log(f"TOPIC: {topic} | {duration}s | seed {SEED[0]} | target score {target} | max rounds {rounds}")
    story = write_script(llm, topic, extra, n, words, per, rounds, target, deadline)
    story["seed"] = SEED[0]; story["characters"] = list({c["id"]:c for c in story["characters"]}.values())
    for i in range(n): story["scenes"][i].update(stage(llm, topic, story, i, n, 3))
    story.update(topic=topic, duration=duration, assets=[])
    validate(story)
    names = []
    for c in story["characters"]:
        if c["kind"] == "creature": names.append(c["model"])
        names += [a["name"] for a in c["accessories"]]
    for sc in story["scenes"]:
        names += [p["name"] for p in sc["landmarks"] + sc["props"]] + ([sc["clutter"]] if sc["clutter"] else [])
    names = list(dict.fromkeys(names))
    log(f"designing {len(names)} objects from scratch: {names}")
    for name in [x for x in names if x!='heart'][:40]:   # built-in heart carries the medical effects
        if time.time() > deadline and name in OBJECTS: log("time budget: using built-in", name); continue
        parts = design(llm, topic, name, 3 if time.time() < deadline else 1)
        if parts: story["assets"].append(dict(id=name, description=name, parts=parts))
    return validate(story)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True); ap.add_argument("--duration", type=int, choices=[30,45,60], default=30)
    ap.add_argument("--extra", default=""); ap.add_argument("--model", required=True); ap.add_argument("--out", default="out/storyboard.json")
    ap.add_argument("--rounds", type=int, default=5); ap.add_argument("--target", type=float, default=8.0)
    ap.add_argument("--minutes", type=int, default=180, help="stop retrying after this long")
    a = ap.parse_args()
    from llama_cpp import Llama
    llm = Llama(model_path=a.model, n_ctx=12288, n_threads=os.cpu_count(), verbose=False)
    sb = plan(llm, a.topic, a.duration, a.extra, max(1,a.rounds), a.target, a.minutes)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(sb, open(a.out,"w"), indent=2); log("FINAL STORYBOARD:\n"+json.dumps(sb, indent=2))
