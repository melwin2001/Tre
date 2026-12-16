"""Stage 1: topic -> storyboard.json using a local GGUF model (llama.cpp)."""
import argparse, json, os
from schema import *

def ask(llm, system, user, schema, temp=0.6):
    for attempt in range(3):
        r = llm.create_chat_completion(
            messages=[{"role":"system","content":system},{"role":"user","content":user+" /no_think"}],
            response_format={"type":"json_object","schema":schema}, temperature=temp, max_tokens=2500, seed=attempt+1)
        try: return json.loads(r["choices"][0]["message"]["content"])
        except json.JSONDecodeError as e: print("bad JSON, retrying:", e)
    raise SystemExit("model failed to return valid JSON 3 times")

def plan(llm, topic, duration, extra=""):
    n = {30:6, 45:8, 60:10}[duration]; words = int(duration*2.3); per = words//n
    system = ("You are an award-winning writer and director of vertical short videos. Write like a great storyteller talking to one person: "
              "short sentences, concrete nouns, strong verbs, real specifics (numbers, names, places) only when you are sure they are true. "
              "No filler such as 'did you know', 'in this video', 'let's dive in', 'fascinating'. Output only JSON. "
              "Never invent facts about real people or events.")
    story = ask(llm, system, f"""Topic: {topic}
Extra instructions: {extra or 'none'}
Write exactly {n} scenes, about {per} words of spoken narration each ({words} words total). Scene 1 opens with a surprising fact, a threat or an open question in under 12 words.
Each later scene adds one NEW piece of information and follows from the one before ('but', 'so', 'then'). The last scene answers the opening question with a memorable line.
title: at most 5 words.
'visual' says what is on screen: place, who, what they do, key props, camera.
characters: recurring people only (empty if none are needed). Colors are #rrggbb.
assets: up to 4 topic-specific props NOT in this list: {', '.join(OBJECTS)}. Build each from simple parts, about 1 to 2 units tall, y is up, base at y=0.""", STORY_SCHEMA(n))
    story = ask(llm, system, f"""You are now a ruthless script editor. Improve this script about '{topic}': sharpen the hook, remove repetition and vague sentences,
replace generalities with concrete true details, cut any claim you are not sure of, and make each 'visual' something that can be staged.
Keep exactly {n} scenes and about {per} words of narration per scene. Return the whole improved JSON.
{json.dumps(story)}""", STORY_SCHEMA(n), 0.5)
    for _ in range(2):        # keep the narration close to the time budget
        count = sum(len(s["narration"].split()) for s in story["scenes"])
        if words*0.75 <= count <= words*1.15: break
        story = ask(llm, system, f"Rewrite this so the narration totals about {words} words ({per} per scene); it has {count}. Keep everything else.\n{json.dumps(story)}", STORY_SCHEMA(n))
    cids=[c["id"] for c in story["characters"]]; aids=[a["id"] for a in story["assets"]]
    for i, sc in enumerate(story["scenes"]):
        v = ask(llm, system, f"""Topic: {topic}. Title: {story['title']}. Scene {i+1} of {n}.
Narration: {sc['narration']}
Visual idea: {sc['visual']}
Characters: {json.dumps({c['id']:c['description'] for c in story['characters']})}
Custom assets: {json.dumps({a['id']:a['description'] for a in story['assets']})}
Choose the staging that literally shows this narration. Vary the camera between scenes and do not reuse the previous environment unless the story stays there. Put the most important thing in the focus slot and use at most 3 other objects. Use bypass_graft or blockage only for heart surgery.""",
                SCENE_SCHEMA(cids, aids), 0.3)
        sc.update(v)
    story.update(topic=topic, duration=duration)
    return validate(story)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True); ap.add_argument("--duration", type=int, choices=[30,45,60], default=30)
    ap.add_argument("--extra", default=""); ap.add_argument("--model", required=True); ap.add_argument("--out", default="out/storyboard.json")
    a = ap.parse_args()
    from llama_cpp import Llama
    llm = Llama(model_path=a.model, n_ctx=8192, n_threads=os.cpu_count(), verbose=False)
    sb = plan(llm, a.topic, a.duration, a.extra)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(sb, open(a.out,"w"), indent=2); print("wrote", a.out)
