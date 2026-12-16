"""Stage 2: narration (Piper voice via sherpa-onnx), synthesized music + SFX, exact timing."""
import argparse, json, subprocess, wave, glob, os
import numpy as np, sherpa_onnx
SR = 44100

KOKORO_SPEAKERS = {"am_adam": 5, "am_michael": 6, "bm_george": 9, "bm_lewis": 10}

def tts_engine(d):
    """Kokoro (natural, Apache-2.0) if the folder has voices.bin, otherwise a Piper voice."""
    model = glob.glob(f"{d}/*.onnx")[0]; common = dict(model=model, tokens=f"{d}/tokens.txt", data_dir=f"{d}/espeak-ng-data")
    if os.path.exists(f"{d}/voices.bin"):
        m = sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(voices=f"{d}/voices.bin", **common), num_threads=4)
        return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=m)), KOKORO_SPEAKERS[os.environ.get("SPEAKER") or "am_michael"]
    m = sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(**common), num_threads=4)
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=m)), 0

def ff_rate(x, rate):
    if rate == SR: return x
    p = subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(rate),"-ac","1","-i","-","-ar",str(SR),"-f","f32le","-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)

def ff(x, filters):
    p = subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",filters,"-ar",str(SR),"-f","f32le","-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)

def env(n, attack, decay):
    t = np.arange(n)/SR
    return np.minimum(1, t/attack)*np.exp(-t/decay)

def music(n, mood):
    """Slow four-chord pad with sub bass, soft pulse and echo."""
    t = np.arange(n)/SR; out = np.zeros(n)
    minor = mood in ("night", "alarm", "cold")
    chords = ([(0,3,7),(-4,0,3),(-7,-4,0),(-2,2,5)] if minor else [(0,4,7),(-3,0,4),(-7,-3,0),(-5,-1,2)])
    bar = int(SR*3.0)
    for j, start in enumerate(range(0, n, bar)):
        m = min(bar+int(SR*.6), n-start); tt = t[start:start+m]
        e = np.minimum(1, np.arange(m)/(SR*.6))*np.minimum(1, (m-np.arange(m))/(SR*.6))
        chord = chords[j % 4]; note = lambda st: 220*2**(st/12)
        for st in chord:
            for det in (.997, 1.003):
                out[start:start+m] += e*(np.sin(2*np.pi*note(st)*det*tt) + .25*np.sin(4*np.pi*note(st)*det*tt))*.16
        out[start:start+m] += e*np.sin(2*np.pi*note(chord[0])/4*tt)*.55
    k = np.arange(int(SR*.3))/SR
    kick = np.sin(2*np.pi*(48*k+50*.04*(1-np.exp(-k/.04))))*np.exp(-k/.1)
    for i in range(0, n-len(kick), int(SR*.75)): out[i:i+len(kick)] += kick*.7
    out = ff(out*.06, "aecho=0.8:0.7:90|180:0.35|0.2,lowpass=f=3200")
    out = np.pad(out, (0, max(0, n-len(out))))[:n].copy()
    f = min(n//2, int(SR*1.2)); out[:f//3] *= np.linspace(0,1,f//3); out[-f:] *= np.linspace(1,0,f)
    return out

def sfx(effect, n):
    rng = np.random.default_rng(1); out = np.zeros(n); t = np.arange(n)/SR
    w = int(SR*.45)   # transition whoosh
    w = min(w, n); out[:w] += np.convolve(rng.standard_normal(w), np.ones(8)/8, "same")*np.sin(np.linspace(0,np.pi,w))**2*.12
    if effect in ("rain","snow","dust"): out += np.convolve(rng.standard_normal(n), np.ones(4)/4,"same")*.02
    if effect == "alarm": out += np.sign(np.sin(2*np.pi*np.cumsum(650+150*np.sin(2*np.pi*1.5*t))/SR))*.025
    if effect == "explosion": out += np.convolve(rng.standard_normal(n), np.ones(60)/60,"same")*env(n,.01,.7)*1.4
    if effect in ("blockage","bypass_graft"):   # heartbeat
        b = int(SR*.15); beat = np.sin(2*np.pi*60*np.arange(b)/SR)*env(b,.005,.04)*.3
        for i in range(0, n-b-int(SR*.25), int(SR*.85)):
            out[i:i+b] += beat; j = i+int(SR*.22); out[j:j+b] += beat*.6
    return out

def build(sb, voice_dir, outdir, fps=24):
    tts, sid = tts_engine(voice_dir); voices = []
    for s in sb["scenes"]:
        a = tts.generate(s["narration"], sid=sid, speed=1.05)
        x = np.array(a.samples, np.float32)
        x = ff_rate(x, a.sample_rate)
        loud = np.flatnonzero(np.abs(x) > .01)           # trim silence so captions stay in sync
        if len(loud): x = x[max(0, loud[0]-int(SR*.02)):loud[-1]+int(SR*.08)]
        voices.append(ff(x, "highpass=f=70,bass=g=3:f=140,treble=g=2:f=6000,acompressor=threshold=-18dB:ratio=3:attack=5:release=80:makeup=2"))
    total = sb["duration"]; n = len(voices); gap = 0.35
    speech = sum(len(v) for v in voices)/SR
    tempo = speech/(total - gap*n)
    if tempo > 1.5: raise SystemExit(f"narration is {speech:.1f}s, too long for {total}s; shorten the script")
    tempo = max(tempo, 0.9)                        # stretch short scripts slightly
    if tempo != 1.0: voices = [ff(v, f"atempo={tempo:.4f}") for v in voices]
    speech = sum(len(v) for v in voices)/SR
    pad = (total - speech)/n                       # spare time is shared between scenes
    frames_total = total*fps; acc = 0.0; start = 0
    mix = np.zeros(total*SR); timeline = []
    for i,(s,v) in enumerate(zip(sb["scenes"], voices)):
        acc += len(v)/SR + pad
        end = frames_total if i == n-1 else round(acc*fps)
        a0, a1 = int(start/fps*SR), int(end/fps*SR)
        lead = int(min(.2, pad/2)*SR); m = min(len(v), a1-a0-lead)
        mix[a0+lead:a0+lead+m] += v[:m]*0.95
        mix[a0:a1] += sfx(s["effect"], a1-a0)
        timeline.append({"start":start/fps, "end":end/fps, "speech_start":(a0+lead)/SR, "speech_end":(a0+lead+m)/SR})
        start = end
    bed = music(len(mix), sb["scenes"][0]["lighting"])
    win = int(SR*.25)                                 # duck the music under the voice
    talk = np.zeros(len(mix))
    for c in timeline: talk[int(c["speech_start"]*SR):int(c["speech_end"]*SR)] = 1
    csum = np.concatenate(([0.0], np.cumsum(np.pad(talk, (win//2, win-win//2), mode="edge"))))
    mix += bed*(1 - .55*(csum[win:win+len(mix)]-csum[:len(mix)])/win)
    mix = np.clip(mix/max(1.0, np.abs(mix).max()/0.97), -1, 1)
    mix = ff(mix, "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=%d" % SR)
    mix = np.pad(mix, (0, max(0, total*SR-len(mix))))[:total*SR]
    with wave.open(f"{outdir}/audio.wav","wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
    json.dump({"fps":fps,"scenes":timeline}, open(f"{outdir}/timeline.json","w"))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--storyboard", required=True); ap.add_argument("--voice", required=True); ap.add_argument("--out", default="out")
    a = ap.parse_args()
    from schema import validate
    os.makedirs(a.out, exist_ok=True)
    build(validate(json.load(open(a.storyboard))), a.voice, a.out)
