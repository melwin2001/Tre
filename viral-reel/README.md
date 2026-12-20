# AI-directed local 3D video generator

Enter **any topic or story** → a local **GPT-OSS 20B** (via Ollama) acts as screenwriter, director, storyboard artist, cinematographer,
procedural 3D artist and animation director → a **Three.js scene engine** builds every scene it designed → **Remotion** renders a
1080×1920 / 30 fps MP4 with captions, transitions, procedural sound effects, music and TTS narration.

No paid API, no OpenAI dependency, no cloud video API. Stack unchanged: Ollama · GPT-OSS 20B · Python · Remotion · Three.js · React/TS · GitHub Actions.

```
topic/story ─▶ 1 story + storyboard ─▶ 2 character bible ─▶ 3 prefabs (set pieces) ─▶ 4 scene-by-scene 3D design
   (each a separate GPT-OSS call, every reply validated, bounded retries with error feedback)
─▶ 5 narration (local TTS) + timing ─▶ 6 QC loop: static checks → real preview frames → (vision model) → AI revision
─▶ 7 soundtrack mix ─▶ 8 continuity audit ─▶ story.json ─▶ Remotion render ─▶ out/short.mp4
```

## Quick start (local)
```bash
ollama pull gpt-oss:20b
npm install && pip install numpy pillow && sudo apt install espeak-ng   # espeak-ng = free local voice (optional)
python3 gen.py "Four friends living in the hills"                      # plans everything, writes story.json (+ audio)
python3 gen.py "World's largest prison" --facts "capacity 20,000 inmates; ..."   # with --facts, every number must come from the facts
npx remotion studio src/index.tsx      # preview interactively
npx remotion render src/index.tsx Viral out/short.mp4 --gl=swangle     # final MP4  (or: python3 gen.py ... --render)
```
No topic/story → the original "surprising size comparison" fun-fact mode (Python computes the numbers, the model cannot invent them).

**GitHub Actions** (`.github/workflows/render.yml`, manual dispatch): installs Ollama + pulls the model, runs self-tests, runs `gen.py`,
stops Ollama (frees RAM), renders, verifies the MP4 with ffprobe and uploads `short.mp4`, `story.json`, all plans, preview frames and logs (even on failure).
Inputs: topic, facts, story, revision_rounds, preview_frames, vision_model (optional), render_scale.

## Logs ("all logs print in the Action")
* Python is unbuffered (`PYTHONUNBUFFERED=1`) and every stage prints timestamped lines `[ 123.4s] [stage] message`, in collapsible `::group::` sections: *0 Setup · 1 Story · 2 Characters · 3 Prefabs · 4 Scenes · 5 Narration · 6 QC · 7 Soundtrack · 8 Final*.
* Every Ollama call streams and prints a **heartbeat every 10 s** (reasoning chars / output chars), so long generations never look frozen; plus tokens and duration at the end.
* Every retry, every auto-fix the validator applied, every QC finding, every revision decision, preview-frame metrics, audio mix events and the browser console of the preview renderer are logged. Errors/warnings become GitHub annotations.
* The render step runs with `--log=verbose` (including the browser console: per-scene node/instance counts and engine warnings). Everything is also uploaded as artifacts (`out/logs/*.log`, `ollama.log`).

## How the AI designs scenes (and why it is not template-based)
The old closed enums are gone. The model writes a **Scene Description Language** (`scene_engine/types.ts`, documented to the model in `director/prompts.py`): terrain
(noise heightfield, rivers, lakes, plateaus), sky/sun/moon/stars/clouds, fog, a scene graph of **primitives** (box, sphere, cylinder, cone, torus, plane, capsule, ring, plus
custom *lathe* revolves, *extrude* outlines and *tube* paths), materials, **GPU-instanced scatter/line/grid/ring repeats** (forests, windows, crowds), reusable **prefabs** it invents per story, lights, particle effects (rain, snow, fire, smoke,
embers, dust, fireflies, leaves, sparks, lightning flashes, confetti, bubbles), characters with actions/emotions/paths, multi-shot camera direction, per-scene ambience/SFX and transitions.
It decides the renderer per scene: `cinematic3d`, `infographic` (counter, bars, ranking, pie, 3D bars), `map` (real world map: globe or flat, country highlight, zoom), `timeline` – and 2D scenes can have a living 3D backdrop.

**Sandbox / safety model (deliberate design decision).** Instead of executing model-written JavaScript, the model's only "code" is JSON plus *animation expressions* (`sin(t*2)*0.3`) run by a tiny
parser/interpreter (`scene_engine/expr.ts`): no `eval`, no property access, whitelisted math only, validated in Python **and** TypeScript. Every reply is schema-validated and clamped (`generation/validation.py`);
resource limits: ≤700 nodes, ≤2000 repeat count, ≤5000 total instances, ≤10 effects, ≤12 lights, bounded recursion; invalid parts are dropped/fixed or sent back to the model; a
**fallback scene** is used only if retries are exhausted. This gives the validation, resource limits, execution restrictions, error handling and fallback you asked for without a JS sandbox that could escape.
If you later want arbitrary generated Three.js, add it as a new node type behind a worker/iframe sandbox; the validator is the place to gate it.

## Characters
`director/character_planner.py` designs a **character bible** (body proportions, skin/eyes, hair style, outfit, accessories, named outfit *variants*, personality). Scenes can only reference
`ref` + optional `variant`; appearance overrides in scenes are ignored by the validator, so characters **cannot** drift between scenes (fingerprints are audited in `director/continuity.py`).
`scene_engine/CharacterBuilder.ts` builds a jointed stylised procedural rig (cached materials) with 21 actions (idle, walk, run, sit, jump, wave, point, cook, fight, react/shock, cheer, sad, talk, carry, climb, kneel, look_around, sleep, dance…), blinking, brows/mouth emotions, held props.
These are **stylised procedural figures, not photoreal humans.** The `CharacterRig` interface is the plug-in point for rigged GLB/skeletal models (not implemented).

## Quality control (`quality/`)
1. `scene_checks.py` (no rendering): empty/sparse scenes, unlit scenes, narration pace, **camera maths** (portrait frustum projection of every character in several samples per shot: out of frame, too tiny, nobody visible), **terrain-aware**
   checks using an exact Python port of the terrain function (verified bit-identical to the TS): camera inside a hill, subject hidden behind terrain; repetition between consecutive scenes; unknown map country names (auto-fixed).
2. `preview.py`: renders **real frames** through Remotion for each scene and analyses pixels (blank/flat, dominant colour, too dark/bright).
3. Optional **vision model** (`OLLAMA_VISION_MODEL`, e.g. `qwen2.5vl:7b`) reviews the frames. GPT-OSS itself never "sees" images. Without a vision model, only 1–2 are used.
4. `revision.py`: problems are sent back to GPT-OSS with the scene JSON; the revision is accepted only if it validates and has no more static errors; unchanged replies don't count as progress. Bounded by `--revision-rounds`. Ollama is unloaded before rendering previews to free RAM.

## Audio (`audio/`, separate from visuals)
`narration.py`: Piper (`PIPER_MODEL=/path/voice.onnx`) or espeak-ng; scene durations are extended to fit the voice-over. `sound_effects.py`: **procedurally synthesised** wind, rain, fire, room tone, forest, water, city, space ambience; footsteps, thunder, door, sizzle,
whoosh, hit, crackle, splash, click; mood-based music (calm, warm, tense, epic, mysterious, upbeat, sad) ducked under the voice. No downloads, no licences.

## Environment variables
`OLLAMA_HOST`, `OLLAMA_MODEL` (gpt-oss:20b), `OLLAMA_THINK` (low|medium|high), `OLLAMA_NUM_CTX` (16384), `OLLAMA_VISION_MODEL`, `REVISION_ROUNDS` (2), `PREVIEW_FRAMES` (2), `PREVIEW_SCALE` (0.5), `NO_PREVIEW=1`, `NO_AUDIO=1`,
`NARRATION_ENGINE` (auto|piper|espeak|none), `PIPER_MODEL`, `ESPEAK_VOICE`, `ESPEAK_SPEED`, `BROWSER_EXECUTABLE`, `TOPIC`/`FACTS`/`STORY`.

## Repository layout
```
gen.py                    orchestrator (stages 0-8, verbose logs)          director/   prompts, story/character/scene planners, continuity
generation/               ollama_client (streaming), retry, schema, validation, log   quality/   scene_checks, terrain port, preview, revision, loop, render_previews.mjs
scene_engine/             types, expr, util, Geometry/Environment/Lighting/Character builders, CameraRig, AnimationEngine, SceneBuilder
renderers/                Cinematic3D, InfographicScene, MapScene, TimelineScene, common     audio/   narration, sound_effects
src/                      Short.tsx (composition, captions, transitions), index.tsx, timeline.ts
tests/                    test_validation.py (32 checks), mock_ollama.py + fixtures, run_mock_pipeline.sh      examples/   generated sample plans
```

## Testing without a GPU
`MOCK_FLAKY=1 tests/run_mock_pipeline.sh "Four friends living in the hills"` runs the **entire** pipeline against `tests/mock_ollama.py`, a fake Ollama that replays hand-written
director answers over the real HTTP API and deliberately misbehaves (truncated JSON, unknown character, hostile expression, framing mistakes the QC must catch).
`python3 tests/test_validation.py` and `npx tsc --noEmit` are fast self-tests (also run in CI).

## Known limitations (read these)
* **Real GPT-OSS 20B output has not been tested** (no Ollama/GPU where this was built). The prompts, retry feedback and validators are designed for a 20B model but their effect on real output quality must be tuned on your machine. Expect to iterate on `director/prompts.py`.
* Characters are stylised primitives; no GLB/skeletal import yet. No depth-of-field. Focus pulls are not implemented.
* Piper TTS and the vision-model path are implemented but untested here; espeak-ng is robotic.
* The Actions workflow YAML is validated and every step's commands were exercised individually, but it has not been run on a real GitHub runner (Ollama install, 20B model pull, apt package names for Chrome libs are unverified).
* `story.json` in the repo is just a placeholder; `gen.py` overwrites it for every topic. `examples/` holds two sample plans (a story and a documentary) used only as tests.
* Software-rendered (swangle) WebGL on CPU is slow on big scenes; the engine uses instancing and a bounded budget to keep it practical.
