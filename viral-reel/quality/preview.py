"""Preview rendering (real frames through Remotion) + image analysis + optional local vision-model review."""
import json, os, subprocess, sys
from generation import log as L
from generation import schema as S
from director import prompts as P
from generation.retry import extract_json

def frames_for(story, per_scene=2, only=None):
    out, start = [], 0
    for s in story["scenes"]:
        n = max(1, round(s["duration"] * story["video"]["fps"]))
        if not only or s["id"] in only:
            for k in range(per_scene):
                frac = [0.5] if per_scene == 1 else [0.3, 0.8] if per_scene == 2 else [0.12, 0.5, 0.88]
                out.append((s["id"], k, start + min(n - 1, int(n * frac[k]))))
        start += n
    return out

def render(story, outdir, per_scene=2, only=None) -> list[tuple]:
    fr = frames_for(story, per_scene, only); os.makedirs(outdir, exist_ok=True)
    args = ["node", "quality/render_previews.mjs", outdir] + [f"{f}:{sid}_{k}" for sid, k, f in fr]
    L.log("preview", f"rendering {len(fr)} preview frames via Remotion (scale {os.environ.get('PREVIEW_SCALE', '0.5')}) ...")
    p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        line = line.rstrip()
        if line and not any(x in line for x in ("deprecated", "Memory reported", "docker run", "lower amount of memory", "differing memory")): L.log("preview", line)
    if p.wait() != 0: raise RuntimeError("preview rendering failed (see log above)")
    return fr

def analyze(path, renderer) -> tuple[dict, list[str]]:
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB")).astype(float); lum = im @ [0.299, 0.587, 0.114]
    h, w = lum.shape; core = lum[int(h * 0.2):int(h * 0.7)]                      # ignore caption bands
    q = (im[int(h * 0.2):int(h * 0.7)] // 32).astype(int).reshape(-1, 3); key = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
    dom = np.bincount(key).max() / key.size
    gx = np.abs(np.diff(core, axis=1)).mean(); gy = np.abs(np.diff(core, axis=0)).mean()
    m = {"mean": round(float(core.mean()), 1), "std": round(float(core.std()), 1), "dominant_color_share": round(float(dom), 3), "edge": round(float(gx + gy), 2)}
    iss = []
    if m["std"] < 6 or m["edge"] < 0.5: iss.append(f"frame is nearly blank/flat (std {m['std']}, edge {m['edge']}): nothing readable is visible - check camera position/aim and that content is in front of the camera")
    elif dom > 0.8: iss.append(f"one flat colour covers {dom:.0%} of the frame: the subject is probably out of view or hidden")
    if m["mean"] < 18: iss.append(f"frame is almost black (mean luminance {m['mean']}): add lights / raise exposure / check the camera is not inside geometry")
    if m["mean"] > 238: iss.append(f"frame is blown out white (mean luminance {m['mean']}): lower light intensities or exposure")
    return m, iss

def vision_review(client, path, scene, chars) -> list[str]:
    vm = os.environ.get("OLLAMA_VISION_MODEL", "").strip()
    if not vm: return []
    try:
        txt = client.chat([{"role": "user", "content": P.VISION.format(idea=scene.get("visual_description", ""), chars=[c["ref"] for c in scene.get("characters", [])])}], f"vision {os.path.basename(path)}", images=[path], model=vm, think="", temperature=0.2)
        r = extract_json(txt); return [] if r.get("ok") else [str(p) for p in r.get("problems", [])][:4]
    except Exception as e:
        L.warn("vision", f"vision review failed ({e!r}); continuing without it"); return []

def review(story, client, outdir, per_scene=2, only=None) -> list[dict]:
    fr = render(story, outdir, per_scene, only); I = []; sc = {s["id"]: s for s in story["scenes"]}
    for sid, k, _ in fr:
        path = os.path.join(outdir, f"{sid}_{k}.png"); m, iss = analyze(path, sc[sid]["renderer"])
        L.log("preview", f"{sid}_{k}: {m}" + ("  PROBLEMS: " + " | ".join(iss) if iss else "  ok"))
        for x in iss: I.append({"scene": sid, "severity": "error", "code": "image", "message": f"[preview frame {k + 1}] {x}"})
        for x in vision_review(client, path, sc[sid], sc[sid].get("characters", [])): I.append({"scene": sid, "severity": "warn", "code": "vision", "message": f"[vision model] {x}"})
    return I
