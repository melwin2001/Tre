import os
import subprocess
from typing import List


def render_preview_frames(
    composition_id: str = "Viral",
    entry: str = "src/index.tsx",
    frames: List[int] | None = None,
    out_dir: str = "out/previews",
) -> List[str]:
    """Render individual preview PNGs via Remotion CLI for inspection."""
    os.makedirs(out_dir, exist_ok=True)
    target_frames = frames or [15, 120, 240]
    outputs: List[str] = []
    for f in target_frames:
        out_path = os.path.join(out_dir, f"frame_{f:04d}.png")
        cmd = [
            "npx", "remotion", "still", entry, composition_id, out_path,
            f"--frame={f}", "--gl=swangle",
        ]
        subprocess.run(cmd, check=True)
        outputs.append(out_path)
    return outputs
