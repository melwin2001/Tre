import json, os, random, re, sys, urllib.request

topic = sys.argv[1].strip()
# (name, total length in km). Python does the math so the model cannot get it wrong.
ITEMS = [("one paper folded 42 times", 2**42 * 0.1e-6), ("a trillion dollar bills, stacked", 1e12 * 0.109e-6),
         ("a billion LEGO bricks, stacked", 1e9 * 9.6e-6), ("a billion footsteps of 75 cm", 1e9 * 0.75e-3),
         ("a billion US pennies, stacked", 1e9 * 1.52e-6)]
TARGETS = [("the trip to the Moon", 384400), ("Earth's equator", 40075), ("the height of the ISS", 400)]
compare = None
facts = os.environ.get("FACTS", "")
story = os.environ.get("STORY", "").strip()
if not topic and not story:
    (a, av), (b, bv) = random.choice(ITEMS), random.choice(TARGETS)
    compare = {"aName": a, "a": round(av), "bName": b, "b": bv}
    topic = f"a surprising size comparison: {a} versus {b}"
    r = av / bv
    ratio = f"{r:.1f} times" if r >= 1 else f"{r * 100:.1f}% of"
    facts = f"{a} is about {round(av):,} km (in theory). That is {ratio} {b}, which is about {bv:,} km."
MODEL = "gpt-oss:20b"
opts = {
    "place": ["city", "space", "ocean", "desert", "forest", "room"],
    "prop": ["none", "rocket", "phone", "money", "car", "tree", "trophy", "building"],
    "action": ["stand", "walk", "jump", "cheer", "shock"],
    "camera": ["wide", "closeup", "orbit"],
}
item = {"type": "object", "required": [*opts, "caption"], "properties": {
    **{k: {"type": "string", "enum": v} for k, v in opts.items()},
    "caption": {"type": "string", "maxLength": 50}}}
schema = {"type": "object", "required": ["scenes"], "properties": {
    "scenes": {"type": "array", "minItems": 6, "maxItems": 6, "items": item}}}
prompt = f"""Plan an 18-second vertical video, 6 scenes, about: {topic}
Facts you may use: {facts or "none given, so avoid specific numbers, dates and claims about real people"}
Scene 1 is a hook of at most 7 words that opens a curiosity gap; the last scene pays it off. Each scene adds something new. Never use a hook the video does not deliver on.
{"Retell this story in order, keeping its meaning, and add no facts: " + story if story else "Write the story yourself."}
 Pick visuals that match each caption.
Captions are at most 50 characters. Be concrete, never vague.
Tell it as a script: question hook, build up, reveal the number, compare, twist, payoff.
Do not reveal the answer in scene 1. Vary the action between scenes. Allowed values: {json.dumps(opts)}
Reply with JSON only: {{"scenes": [{{"place": "", "prop": "", "action": "", "camera": "", "caption": ""}}]}}"""

for attempt in range(3):
    body = {"model": MODEL, "stream": False, "think": "low", "format": schema,
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    try:
        text = json.load(urllib.request.urlopen(req, timeout=3600))["message"]["content"]
        scenes = json.loads(text[text.find("{"):text.rfind("}") + 1])["scenes"]
        assert len(scenes) == 6, "need 6 scenes"
        for s in scenes:
            assert all(s[k] in v for k, v in opts.items()), f"bad value in {s}"
            assert 0 < len(s["caption"].strip()) <= 50, "bad caption"
            if compare:
                nums = lambda t: set(re.findall(r"\d+(?:\.\d+)?", t.replace(",", "")))
                assert nums(s["caption"]) <= nums(facts), f"invented number: {s['caption']}"
        json.dump({"scenes": scenes, "compare": compare}, open("story.json", "w"), indent=1)
        print(json.dumps(scenes, indent=1))
        break
    except Exception as e:
        print(f"attempt {attempt + 1} failed: {e!r}")
else:
    sys.exit("no valid story after 3 attempts")
