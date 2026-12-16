# Topic-to-video (GitHub Actions)

## Run it
1. Push this folder to a GitHub repository (keep `.github/`).
2. Actions → **Generate video** → Run workflow → enter a topic, duration, style.
3. Download the **video** artifact (MP4 + storyboard.json).

## Architecture
topic → `src/plan.py` (Qwen3-4B, JSON-schema-constrained: script, then staging per scene)
→ `src/audio.py` (Piper "joe" voice, deepened; synthesized music/SFX; scene timing from real speech length)
→ `src/render.mjs` + `web/` (three.js in headless Chromium, frames piped to ffmpeg)
→ `src/verify.py` (fails the run unless H.264 1080x1920 with audio at the right length)

## Choices
- Voice: Kokoro (Apache-2.0), speakers am_michael (default), am_adam, bm_george, bm_lewis. A Piper voice folder also works.
- Script model: Qwen3-8B (default) or Qwen3-4B (faster). The script is drafted, then edited in a second pass.
- Look: physically based lighting, soft shadows, bloom and colour grade; textured sets; jointed characters; two shots per longer scene; word-highlighted captions. Rendered at 720x1280, scaled to 1080x1920 (PS1: 360x640, hard pixels).
- Render time is about 1 second per frame on a single CPU core (measured on a 5 s clip), so allow roughly 30 minutes for a 60 s video.

## Limits
- Visual variety comes from 14 environments, ~40 props, characters with outfits/hats, and up to 4 props the model builds from basic shapes per video. Unusual subjects will look approximate. Add props in `web/assets.js` and names in `src/schema.py`.
- A small local model can get facts wrong. Check medical, historical and crime videos before publishing.

## Local tests
`python tests/test_plan.py && python tests/make_fixtures.py && python tests/stress.py`
