"""Local, free text-to-speech. Engines: piper (best quality, needs PIPER_MODEL=/path/voice.onnx) or espeak-ng (always available via apt). Kept separate from visuals."""
import os, shutil, subprocess, wave
from generation import log as L

def engine() -> str | None:
    want = os.environ.get("NARRATION_ENGINE", "auto").lower()
    if want == "none": return None
    if want in ("auto", "piper") and shutil.which("piper") and os.environ.get("PIPER_MODEL") and os.path.exists(os.environ["PIPER_MODEL"]): return "piper"
    if want in ("auto", "espeak") and shutil.which("espeak-ng"): return "espeak"
    return None

def wav_seconds(path):
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

def synthesize(scenes, outdir) -> dict:
    """Returns {scene_id: wav_path}. Empty dict if no engine is available (video is then silent apart from music/sfx)."""
    eng = engine()
    if not eng: L.warn("narration", "no TTS engine found (install espeak-ng, or piper + PIPER_MODEL): video will have no voice-over"); return {}
    os.makedirs(outdir, exist_ok=True); out = {}
    L.log("narration", f"engine: {eng}")
    for s in scenes:
        path = os.path.join(outdir, f"{s['id']}.wav"); text = s["narration"]
        try:
            if eng == "piper": subprocess.run(["piper", "--model", os.environ["PIPER_MODEL"], "--output_file", path], input=text, text=True, check=True, capture_output=True)
            else:
                # slightly slower than default + lower pitch = calmer, more natural documentary pacing
                subprocess.run(["espeak-ng", "-v", os.environ.get("ESPEAK_VOICE", "en-us"), "-s", os.environ.get("ESPEAK_SPEED", "150"), "-p", "40", "-g", "4", "-w", path, text], check=True, capture_output=True)
            out[s["id"]] = path; L.log("narration", f"  {s['id']}: {wav_seconds(path):.2f}s  \"{text[:70]}\"")
        except Exception as e:
            L.warn("narration", f"{s['id']}: TTS failed ({e!r}); scene will be silent")
    return out
