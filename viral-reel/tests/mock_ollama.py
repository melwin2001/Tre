#!/usr/bin/env python3
"""A fake Ollama server for testing the pipeline offline. It replays hand-written 'director' answers (tests/fixtures) over the real
Ollama HTTP API (/api/tags, streaming /api/chat, /api/generate). It is NOT an AI: it tests plumbing, validation, retries, QC and rendering.
MOCK_FLAKY=1 makes it misbehave like a real model (truncated JSON, unknown character, hostile expression) so retry paths are exercised."""
import json, os, re, sys, time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "fixtures"))
import four_friends as FF, prison as PR

FLAKY = os.environ.get("MOCK_FLAKY") == "1"; calls = Counter()

def pick(first):
    return PR if re.search(r"prison", first, re.I) else FF

def outline_for(fx):
    o = json.loads(json.dumps(fx.OUTLINE))
    for s in o["scenes"]: s.pop("id", None)
    return o

def reply(msgs):
    first = msgs[0]["content"]; m = re.search(r"\[\[STAGE:(\w+)(?::(\w+))?\]\]", first)
    if not m: return json.dumps({"ok": True, "problems": []})
    stage, sid = m.group(1), m.group(2); fx = pick(first); calls[(stage, sid)] += 1; n = calls[(stage, sid)]
    if stage == "story": return json.dumps(outline_for(fx))
    if stage == "characters": return json.dumps({"characters": getattr(fx, "CHARACTERS", [])})
    if stage == "prefabs": return json.dumps({"prefabs": fx.PREFABS})
    if stage == "scene":
        sc = next(s for s in fx.SCENES if s["id"] == sid)
        if FLAKY and sid == "s2" and n == 1: return json.dumps(sc)[: len(json.dumps(sc)) // 2]        # truncated JSON
        if FLAKY and sid == "s4" and n == 1:
            bad = json.loads(json.dumps(sc)); bad["characters"].append({"ref": "bob", "position": [0, 0, 0], "action": "moonwalk"})
            bad["objects"].append({"shape": "dragon", "size": [1]}); bad["objects"].append({"shape": "box", "size": [1, 1, 1], "anim": {"position.y": "__import__('os').system('x')"}})
            return json.dumps(bad)
        return json.dumps(sc)
    if stage == "revise":
        return json.dumps(getattr(fx, "REVISED", {}).get(sid) or next(s for s in fx.SCENES if s["id"] == sid))
    return "{}"

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path.startswith("/api/tags"): self._send(200, json.dumps({"models": [{"name": "gpt-oss:20b"}]}).encode())
        else: self._send(404, b"{}")
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        if self.path.startswith("/api/generate"): return self._send(200, b"{}")
        text = reply(req["messages"]); self.send_response(200); self.send_header("Content-Type", "application/x-ndjson"); self.end_headers()
        w = lambda d: (self.wfile.write((json.dumps(d) + "\n").encode()), self.wfile.flush())
        w({"message": {"role": "assistant", "thinking": "(mock reasoning) planning the scene..."}, "done": False}); time.sleep(0.05)
        for i in range(0, len(text), 4000): w({"message": {"role": "assistant", "content": text[i:i + 4000]}, "done": False})
        w({"message": {"role": "assistant", "content": ""}, "done": True, "eval_count": len(text) // 4})

if __name__ == "__main__":
    port = int(os.environ.get("MOCK_PORT", "11500")); print(f"mock ollama on :{port} flaky={FLAKY}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
