"""Procedural sound effects, ambience and music (numpy only - no downloads, no licences) + final mix with narration ducking."""
import wave
import numpy as np
from generation import log as L

SR = 32000

def _rng(seed): return np.random.default_rng(seed)
def _ma(x, k):
    k = max(1, int(k)); c = np.cumsum(np.insert(x, 0, 0.0)); out = np.empty_like(x); h = k // 2
    idx = np.arange(len(x)); lo = np.clip(idx - h, 0, len(x)); hi = np.clip(idx - h + k, 0, len(x))
    out = (c[hi] - c[lo]) / np.maximum(1, hi - lo); return out
def _lp(x, k): return _ma(x, k)
def _hp(x, k): return x - _ma(x, k)
def _t(d): return np.arange(int(d * SR)) / SR
def _norm(x, peak=1.0): m = np.max(np.abs(x)) or 1.0; return x / m * peak
def _env(n, a, r):
    e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR)); e[:na] = np.linspace(0, 1, min(na, n)); e[-nr:] = np.minimum(e[-nr:], np.linspace(1, 0, min(nr, n))); return e

# ---------------- ambience (loopable beds) ----------------
def ambience(kind, d, seed=1):
    r = _rng(seed); t = _t(d); n = len(t); w = r.standard_normal(n)
    if kind == "wind":
        x = _lp(w, 90) * 3.0 * (0.55 + 0.45 * np.sin(2 * np.pi * (0.13 * t + r.random())) * np.sin(2 * np.pi * 0.31 * t + 1)) + 0.15 * _lp(w, 12) * np.sin(2 * np.pi * 0.2 * t) ** 2
    elif kind == "rain":
        x = 0.55 * _hp(w, 6) * 0.6 + 0.5 * _lp(w, 40) * 2.0
        for _ in range(int(d * 40)):
            i = r.integers(0, n - 200); x[i:i + 120] += r.standard_normal(120) * np.exp(-np.arange(120) / 18) * 0.5
    elif kind == "fire":
        x = _lp(w, 35) * 2.0 * (0.7 + 0.3 * np.sin(2 * np.pi * 1.7 * t))
        for _ in range(int(d * 14)):
            i = r.integers(0, n - 600); L_ = r.integers(150, 500); x[i:i + L_] += _hp(r.standard_normal(L_), 4) * np.exp(-np.arange(L_) / (L_ / 4)) * r.uniform(0.5, 2.5)
    elif kind == "room": x = _lp(w, 250) * 2.5 + 0.12 * np.sin(2 * np.pi * 50 * t) + 0.06 * np.sin(2 * np.pi * 100 * t)
    elif kind == "forest":
        x = _lp(w, 120) * 1.8 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * t + 2))
        for _ in range(int(d * 0.9)):
            i = r.integers(0, max(1, n - int(0.4 * SR))); L_ = int(r.uniform(0.08, 0.2) * SR); tt = np.arange(L_) / SR; f0 = r.uniform(2400, 4200)
            x[i:i + L_] += 0.25 * np.sin(2 * np.pi * (f0 + 900 * tt / tt[-1] * r.choice([-1, 1]) * 2) * tt) * np.hanning(L_) * (1 + np.sin(2 * np.pi * 28 * tt))
    elif kind == "water": x = _lp(w, 18) * 2.2 * (0.6 + 0.4 * np.sin(2 * np.pi * (0.9 * t + 0.2 * np.sin(2 * np.pi * 0.3 * t))))
    elif kind == "city": x = _lp(w, 200) * 2.4 + 0.5 * _lp(w, 30) * np.sin(2 * np.pi * 0.07 * t) ** 2 + 0.06 * np.sin(2 * np.pi * 110 * t)
    elif kind == "space": x = 0.3 * np.sin(2 * np.pi * 55 * t) + 0.2 * np.sin(2 * np.pi * 82.4 * t + np.sin(2 * np.pi * 0.1 * t)) + 0.05 * _lp(w, 400)
    else: return np.zeros(n)
    return _norm(x, 0.6) * _env(n, 0.5, 0.5)

# ---------------- one-shot sound effects ----------------
def sfx(kind, seed=1):
    r = _rng(seed)
    if kind == "footsteps":
        n = int(3.5 * SR); x = np.zeros(n)
        for k in range(7):
            i = int(k * 0.5 * SR); L_ = int(0.14 * SR); tt = np.arange(L_) / SR
            x[i:i + L_] += (_lp(r.standard_normal(L_), 30) * 2 + 0.6 * np.sin(2 * np.pi * 85 * tt)) * np.exp(-tt * 28) * r.uniform(0.7, 1.0)
        return _norm(x, 0.8)
    if kind == "thunder":
        n = int(3.5 * SR); tt = np.arange(n) / SR; w = r.standard_normal(n)
        x = _lp(w, 260) * 6 * (1 - np.exp(-tt * 40)) * np.exp(-tt * 1.1) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt)) + 0.3 * np.sin(2 * np.pi * 42 * tt) * np.exp(-tt * 1.5)
        x[:int(0.06 * SR)] += _hp(w[:int(0.06 * SR)], 4) * np.linspace(1, 0, int(0.06 * SR)); return _norm(x, 0.95)
    if kind == "door":
        n = int(1.0 * SR); tt = np.arange(n) / SR; f = 170 + 130 * tt / tt[-1]
        x = 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.6 * np.sin(2 * np.pi * 38 * tt)) * np.hanning(n) * (tt < 0.7)
        i = int(0.72 * SR); L_ = int(0.25 * SR); x[i:i + L_] += (_lp(r.standard_normal(L_), 25) * 3 + np.sin(2 * np.pi * 70 * np.arange(L_) / SR)) * np.exp(-np.arange(L_) / SR * 22); return _norm(x, 0.8)
    if kind == "sizzle":
        n = int(2.0 * SR); tt = np.arange(n) / SR; x = _hp(r.standard_normal(n), 5) * (0.5 + 0.5 * r.random(n) ** 3) * (1 - np.exp(-tt * 20)) * np.exp(-tt * 0.5); return _norm(x, 0.5)
    if kind == "whoosh":
        n = int(1.1 * SR); tt = np.arange(n) / SR; w = r.standard_normal(n); x = np.zeros(n)
        for k, (kk, g) in enumerate(((60, 1.0), (20, 0.8), (8, 0.5))): x += _lp(w, kk) * g * np.sin(np.pi * np.clip(tt / 1.1 + k * 0.05, 0, 1)) ** 2
        return _norm(x, 0.7)
    if kind == "hit":
        n = int(1.2 * SR); tt = np.arange(n) / SR; x = 0.9 * np.sin(2 * np.pi * (60 - 25 * tt) * tt) * np.exp(-tt * 5) + _lp(r.standard_normal(n), 10) * np.exp(-tt * 40) * 1.5; return _norm(x, 0.95)
    if kind == "crackle": return _norm(ambience("fire", 2.0, seed), 0.7)
    if kind == "splash":
        n = int(1.0 * SR); tt = np.arange(n) / SR; x = _hp(r.standard_normal(n), 10) * np.exp(-tt * 7) * (1 - np.exp(-tt * 120)) + _lp(r.standard_normal(n), 40) * np.exp(-tt * 10); return _norm(x, 0.7)
    if kind == "click": n = int(0.1 * SR); tt = np.arange(n) / SR; return _norm(_hp(r.standard_normal(n), 3) * np.exp(-tt * 120), 0.6)
    return np.zeros(100)

# ---------------- music ----------------
MOODS = {  # root midi, scale intervals, bpm, chord degrees, brightness
    "calm": (57, [0, 2, 4, 7, 9], 72, [0, 3, 4, 2], 0.8), "warm": (55, [0, 2, 4, 7, 9], 84, [0, 4, 5, 3], 1.0), "tense": (50, [0, 1, 3, 5, 6, 8], 96, [0, 1, 0, 5], 0.6),
    "epic": (52, [0, 2, 3, 5, 7, 8, 10], 100, [0, 5, 6, 4], 1.2), "mysterious": (48, [0, 2, 3, 6, 7], 66, [0, 2, 1, 3], 0.7), "upbeat": (60, [0, 2, 4, 5, 7, 9, 11], 118, [0, 4, 5, 3], 1.3), "sad": (57, [0, 2, 3, 5, 7, 8, 10], 60, [0, 5, 3, 4], 0.7)}
def _hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def music(mood, d, seed=1):
    root, sc, bpm, prog, bright = MOODS.get(mood, MOODS["calm"]); r = _rng(seed); n = int(d * SR); x = np.zeros(n); beat = 60 / bpm
    note = lambda deg, oct_=0: root + 12 * oct_ + 12 * (deg // len(sc)) + sc[deg % len(sc)]
    bar = 4 * beat; nb = int(d / bar) + 1
    for b in range(nb):
        deg = prog[b % len(prog)]; t0 = b * bar; i0 = int(t0 * SR); L_ = min(n - i0, int((bar + 1.0) * SR))
        if L_ <= 0: break
        tt = np.arange(L_) / SR; env = np.minimum(1, tt / 0.5) * np.exp(-np.maximum(0, tt - bar) * 3)
        for k in (0, 2, 4):
            f = _hz(note(deg + k, 0)); x[i0:i0 + L_] += 0.09 * env * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.004 * tt) + 0.2 * bright * np.sin(2 * np.pi * 2 * f * tt))
        fb = _hz(note(deg, -1)); x[i0:i0 + L_] += 0.16 * env * np.sin(2 * np.pi * fb * tt)
        for q in range(8):  # arpeggio on 8th notes
            if r.random() < 0.25: continue
            j0 = i0 + int(q * beat / 2 * SR); l2 = min(n - j0, int(0.7 * SR))
            if l2 <= 0: break
            t2 = np.arange(l2) / SR; f = _hz(note(deg + [0, 2, 4, 7, 4, 2, 7, 9][q] , 1)); x[j0:j0 + l2] += 0.06 * bright * np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 5)
    return _norm(x, 0.5) * _env(n, 1.5, 2.5)

# ---------------- mixing ----------------
def read_wav(path):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    return np.interp(np.arange(int(len(a) * SR / sr)) / SR, np.arange(len(a)) / sr, a) if sr != SR else a

def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def build_soundtrack(story, narration: dict, out_path, mood="calm", seed=7):
    scenes = story["scenes"]; total = sum(s["duration"] for s in scenes) + 0.3; n = int(total * SR)
    mus, amb, fx, nar = music(mood, total, seed), np.zeros(n), np.zeros(n), np.zeros(n); t0 = 0.0
    L.log("audio", f"mixing {total:.1f}s soundtrack: music '{mood}', ambience, sfx, narration ({len(narration)} clips)")
    for s in scenes:
        i0 = int(t0 * SR); d = s["duration"]
        if s.get("ambience", "none") != "none":
            a = ambience(s["ambience"], d + 0.8, seed + len(s["id"])); a = a[:max(0, min(len(a), n - i0))]; amb[i0:i0 + len(a)] += a; L.log("audio", f"  {s['id']}: ambience {s['ambience']}")
        for e in s.get("sfx", []):
            x = sfx(e["type"], seed + int(e["at"] * 10)) * float(e.get("gain", 1)); j = i0 + int(e["at"] * SR); x = x[:max(0, n - j)]; fx[j:j + len(x)] += x; L.log("audio", f"  {s['id']}: sfx {e['type']} @ {e['at']:.1f}s")
        if s["id"] in narration:
            v = read_wav(narration[s["id"]]); j = i0 + int(0.2 * SR); v = v[:max(0, n - j)]; nar[j:j + len(v)] += v
        t0 += d
    if np.max(np.abs(nar)) > 0: nar = nar / np.max(np.abs(nar)) * 0.9
    duck = np.clip(_ma(np.abs(nar), int(0.25 * SR)) * 6, 0, 1)
    mix = mus * (0.55 - 0.38 * duck) + amb * (0.35 - 0.15 * duck) + fx * 0.6 + nar * 1.0
    rms = float(np.sqrt(np.mean(mix[np.abs(mix) > 1e-4] ** 2))) or 1.0           # loudness-normalise to ~ -16 dB RMS (social-video level)
    gain = min(4.0, 0.158 / rms); L.log("audio", f"loudness: rms {20 * np.log10(rms):.1f} dB -> applying {20 * np.log10(gain):+.1f} dB, soft limiter")
    mix = np.tanh(mix * gain) * 0.95; write_wav(out_path, mix); L.log("audio", f"wrote {out_path}")
