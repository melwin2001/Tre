# Topic-to-Video GitHub Action

Enter a new topic every time you run the workflow. The action uses a local quantized Qwen model to write a short script and storyboard, generates offline narration with espeak-ng, renders a vertical low-poly 3D-style scene sequence in Three.js, and combines the frames and voice with FFmpeg.

## Setup
1. Create or open a GitHub repository.
2. Upload the contents of this folder to the repository root. Keep `.github/workflows/create-video.yml` in that exact path.
3. Open **Actions** → **Create Topic Video** → **Run workflow**.
4. Enter your topic, choose duration/style/voice, then run.
5. When the run finishes, open its summary and download the `topic-video-*` artifact. The finished video is `output/final_video.mp4`.

## What it produces
- `final_video.mp4` — vertical 720×1280 H.264 video with narration.
- `storyboard.json` — generated story and shot plan.
- `script.txt` — narration text.
- `narration.wav` — generated voice.
- `README.txt` — run details.

## Important limitations
- GitHub Actions uses CPU-only inference. The first run downloads the Qwen2.5 3B GGUF model and can take several minutes; rendering 30 seconds at 24 fps means 720 browser-rendered frames and can also take time.
- The scene renderer builds low-poly 3D-style environments and props procedurally from the storyboard's nouns. It is not a full asset-generation system and does not reproduce every custom object or the original Claude skill's full production quality. Unknown nouns are represented by generic low-poly props. The selected visual style changes the storyboard direction but both options currently use the same renderer.
- This is a self-contained adaptation inspired by a topic-driven low-poly workflow; it does not automatically install or execute the linked Claude Code skill files. No paid API key is required.
- If the model repository changes or the model download is rate-limited, the run may fail. No Hugging Face token is required for this public model under normal conditions.

## Change settings
Edit `.github/workflows/create-video.yml` to change defaults. The model can be changed in `generate_video.py` inside `hf_hub_download`.
