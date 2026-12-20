#!/usr/bin/env python3
"""AI film crew: turns a topic/story into a fully planned, validated, previewed and audio-mixed story.json that Remotion renders.
Everything runs locally through Ollama (default model gpt-oss:20b). Every stage logs verbosely (GitHub Actions groups/annotations supported).

  python3 gen.py "Four friends living in the hills"
  python3 gen.py "World's largest prison" --facts "..."   # numbers in the video may then only come from the facts
Env/flags: see README.md."""
import argparse, json, os, random, re, shutil, sys, time
from generation import log as L, schema as S
from generation.ollama_client import OllamaClient, OllamaError, HOST
from generation.validation import numbers_in
from director.story_planner import plan_story
from director.character_planner import plan_characters
from director.scene_planner import plan_prefabs, plan_scenes
from director import continuity
from quality import loop as QC
from audio import narration as NAR, sound_effects as SFX

# (name, total length in km). Python does the math so the model cannot get it wrong.   [kept from the original project]
ITEMS = [("one paper folded 42 times", 2**42 * 0.1e-6), ("a trillion dollar bills, stacked", 1e12 * 0.109e-6), ("a billion LEGO bricks, stacked", 1e9 * 9.6e-6),
         ("a billion footsteps of 75 cm", 1e9 * 0.75e-3), ("a billion US pennies, stacked", 1e9 * 1.52e-6)]
TARGETS = [("the trip to the Moon", 384400), ("Earth's equator", 40075), ("the height of the ISS", 400)]

def retime(sc, new):
    f = new / sc["duration"]
    if abs(f - 1) < 1e-3: return
    for s in sc["camera"]["shots"]: s["start"], s["end"] = round(s["start"] * f, 3), round(s["end"] * f, 3)
    for c in sc.get("characters", []):
        for a in c.get("actions", []): a["from"] = round(a["from"] * f, 3)
    for e in sc.get("effects", []):
        if "times" in e: e["times"] = [round(t * f, 3) for t in e["times"]]
    for e in sc.get("sfx", []): e["at"] = round(e["at"] * f, 3)
    sc["duration"] = round(new, 3)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", nargs="?", default=os.environ.get("TOPIC", ""))
    ap.add_argument("--facts", default=os.environ.get("FACTS", "")); ap.add_argument("--story", default=os.environ.get("STORY", ""))
    ap.add_argument("--no-preview", action="store_true", default=os.environ.get("NO_PREVIEW") == "1"); ap.add_argument("--no-audio", action="store_true", default=os.environ.get("NO_AUDIO") == "1")
    ap.add_argument("--revision-rounds", type=int, default=int(os.environ.get("REVISION_ROUNDS", "2"))); ap.add_argument("--preview-frames", type=int, default=int(os.environ.get("PREVIEW_FRAMES", "2")))
    ap.add_argument("--work", default="out/work"); ap.add_argument("--render", action="store_true", help="also render out/short.mp4 with Remotion")
    a = ap.parse_args()
    topic, facts, story_text, compare = a.topic.strip(), a.facts.strip(), a.story.strip(), None
    os.makedirs(a.work, exist_ok=True)
    if not topic and not story_text:
        (an, av), (bn, bv) = random.choice(ITEMS), random.choice(TARGETS)
        compare = {"aName": an, "a": round(av), "bName": bn, "b": bv}; topic = f"a surprising size comparison: {an} versus {bn}"
        r = av / bv; ratio = f"{r:.1f} times" if r >= 1 else f"{r * 100:.1f}% of"
        facts = f"{an} is about {round(av):,} km (in theory). That is {ratio} {bn}, which is about {bv:,} km."
    facts_numbers = numbers_in(facts) if facts else None
    client = OllamaClient()
    with L.group("0/8 Setup"):
        L.log("setup", f"topic={topic!r} story={'yes' if story_text else 'no'} facts={'yes' if facts else 'no'} compare={compare is not None}")
        L.log("setup", f"model={client.model} think={client.think} ctx={client.num_ctx} host={HOST} revision_rounds={a.revision_rounds} previews={not a.no_preview} audio={not a.no_audio}")
        try: client.ping()
        except OllamaError as e: L.error("setup", str(e)); sys.exit(2)
    t0 = time.time()
    with L.group("1/8 Story understanding + narrative + storyboard"):
        outline = plan_story(client, topic, facts, story_text, facts_numbers); json.dump(outline, open(f"{a.work}/1_outline.json", "w"), indent=1)
    with L.group("2/8 Character design"):
        chars = plan_characters(client, outline); json.dump(chars, open(f"{a.work}/2_characters.json", "w"), indent=1)
    with L.group("3/8 Reusable set pieces (prefabs)"):
        prefabs = plan_prefabs(client, outline, chars); json.dump(prefabs, open(f"{a.work}/3_prefabs.json", "w"), indent=1)
    with L.group("4/8 Scene-by-scene 3D design"):
        scenes = plan_scenes(client, outline, chars, prefabs, facts, facts_numbers)
        for s in scenes: json.dump(s, open(f"{a.work}/4_scene_{s['id']}.json", "w"), indent=1)
    cont = continuity.enforce(scenes, chars)
    story = {"title": outline["title"], "genre": outline["genre"], "style": outline["visual_style"], "tone": outline["tone"], "logline": outline["logline"], "music_mood": outline["music_mood"],
             "video": {"fps": S.FPS, "width": S.WIDTH, "height": S.HEIGHT}, "characters": chars, "prefabs": prefabs, "scenes": scenes, "continuity": cont, "audio": {}, "compare": compare, "facts": facts}
    save = lambda: json.dump(story, open("story.json", "w"), indent=1)
    save()
    narr = {}
    with L.group("5/8 Narration + timing"):
        if a.no_audio: L.log("narration", "disabled")
        else:
            narr = NAR.synthesize(scenes, "public/audio/narration"); lens = {}
            for s in scenes:
                if s["id"] in narr:
                    ln = NAR.wav_seconds(narr[s["id"]]); lens[s["id"]] = round(ln, 2); need = ln + 0.5
                    if need > s["duration"]: L.log("timing", f"{s['id']}: voice-over {ln:.1f}s > planned {s['duration']}s -> extending scene to {need:.1f}s"); retime(s, need)
            story["audio"]["narration_lengths"] = lens
        save()
    with L.group("6/8 Quality control + AI revision"):
        report = QC.run(client, story, outline, chars, prefabs, facts_numbers, a.revision_rounds, not a.no_preview, a.preview_frames, save, a.work)
    with L.group("7/8 Soundtrack"):
        if a.no_audio: L.log("audio", "disabled")
        else:
            os.makedirs("public/audio", exist_ok=True)
            SFX.build_soundtrack(story, narr, "public/audio/soundtrack.wav", story["music_mood"]); story["audio"]["soundtrack"] = "audio/soundtrack.wav"
    with L.group("8/8 Final checks"):
        errs = continuity.verify(story)
        for e in errs: L.error("final", e)
        save(); json.dump(story, open(f"{a.work}/story_final.json", "w"), indent=1)
        total = sum(s["duration"] for s in story["scenes"])
        L.log("final", f"story.json written: '{story['title']}', {len(story['scenes'])} scenes, {total:.1f}s, planning took {time.time() - t0:.0f}s, {client.calls} model calls")
        for s in story["scenes"]: L.log("final", f"  {s['id']} {s['renderer']:11} {s['duration']:>5.1f}s fallback={s.get('fallback', False)} :: {s['narration'][:60]}")
        if errs: sys.exit(3)
    if a.render:
        with L.group("Render"):
            rc = os.system("npx remotion render src/index.tsx Viral out/short.mp4 --gl=swangle --log=verbose")
            sys.exit(rc >> 8)

if __name__ == "__main__":
    main()
