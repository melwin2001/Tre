# Fully Local AI-Directed 3D Video Generator

Modular upgrade of `viral-reel` using **Ollama + GPT-OSS 20B**, **Python**, **Remotion**, **Three.js**, **React**, and **TypeScript** — with zero paid APIs.

## What Changed
- Removed the fixed-enum schema in `gen.py` (6 places / 7 props / 5 actions / 3 cameras).
- Added a modular **Director -> Generation -> Quality -> Audio -> Scene Engine -> Renderers** pipeline.
- Every scene can now choose its own renderer (`Cinematic3D`, `CharacterScene`, `EnvironmentScene`, `InfographicScene`, `MapScene`, `TimelineScene`), custom 3D objects, procedural counts/spreads, materials, animations, lighting, atmospheric effects (`rain`, `snow`, `dust`, `stars`), camera movements, and duration.
- Characters are defined once in a master character sheet and reused consistently across all scenes.

## Project Structure
- `gen.py` — main pipeline orchestrator
- `director/` — `prompts.py`, `story_planner.py`, `character_planner.py`, `scene_planner.py`, `continuity.py`
- `generation/` — `ollama_client.py`, `schema.py`, `validation.py`, `retry.py`
- `quality/` — `scene_checks.py`, `preview.py`, `revision.py`
- `audio/` — `narration.py` (optional `espeak-ng`), `sound_effects.py`
- `scene_engine/` — `SceneBuilder.tsx`, `GeometryBuilder.tsx`, `EnvironmentBuilder.tsx`, `CharacterBuilder.tsx`, `LightingBuilder.tsx`, `CameraRig.tsx`, `AnimationEngine.tsx`, `types.ts`
- `renderers/` — `Cinematic3D.tsx`, `CharacterScene.tsx`, `EnvironmentScene.tsx`, `InfographicScene.tsx`, `MapScene.tsx`, `TimelineScene.tsx`
- `src/` — `Short.tsx`, `index.tsx`
- `.github/workflows/render.yml` — automated Ollama + Remotion CI render

## Quick Start (Local)
```bash
# 1. Start Ollama with GPT-OSS 20B
ollama serve
ollama pull gpt-oss:20b

# 2. Generate story & 3D scene plans
python3 gen.py "Four friends living in the hills"

# 3. Install Node dependencies & typecheck
npm install
npm run typecheck

# 4. Render 9:16 video
npm run render
```
