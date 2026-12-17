import os
import shutil
import subprocess
from typing import Any, Dict, List


def generate_narration_files(plan: Dict[str, Any], out_dir: str = "out/audio") -> List[str]:
    """Optional free local TTS using espeak-ng or piper if installed."""
    os.makedirs(out_dir, exist_ok=True)
    generated: List[str] = []
    espeak = shutil.which("espeak-ng") or shutil.which("espeak")
    if not espeak:
        print("[audio] No local TTS binary (espeak-ng/espeak) found; skipping audio generation.")
        return generated

    for scene in plan.get("scenes", []):
        text = (scene.get("narration") or scene.get("caption") or "").strip()
        if not text:
            continue
        wav = os.path.join(out_dir, f"{scene['id']}.wav")
        subprocess.run([espeak, "-s", "155", "-w", wav, text], check=True)
        generated.append(wav)
    return generated
