"""Minimal streaming Ollama client (stdlib only). Streams so long generations print progress to the log instead of looking frozen."""
import base64, json, os, time, urllib.error, urllib.request
from . import log as L

HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
if not HOST.startswith("http"): HOST = "http://" + HOST
MODEL = os.environ.get("OLLAMA_MODEL", "gpt-oss:20b")

class OllamaError(RuntimeError): pass

class OllamaClient:
    def __init__(self, model: str = MODEL, think: str | None = None, num_ctx: int | None = None, timeout: int = 3600):
        self.model, self.timeout = model, timeout
        self.think = think or os.environ.get("OLLAMA_THINK", "medium")
        self.num_ctx = num_ctx or int(os.environ.get("OLLAMA_NUM_CTX", "16384"))
        self.calls, self.total_chars = 0, 0

    def models(self) -> list[str]:
        with urllib.request.urlopen(f"{HOST}/api/tags", timeout=15) as r:
            return [m["name"] for m in json.load(r).get("models", [])]

    def ping(self) -> None:
        try: names = self.models()
        except Exception as e: raise OllamaError(f"cannot reach Ollama at {HOST}: {e!r}")
        L.log("ollama", f"server {HOST} reachable; models installed: {names}")
        if not any(n == self.model or n.split(":")[0] == self.model.split(":")[0] and ":" not in self.model for n in names):
            raise OllamaError(f"model {self.model!r} not installed (run: ollama pull {self.model})")

    def chat(self, messages: list[dict], label: str, json_mode: bool = True, think: str | None = None, images: list[str] | None = None,
             model: str | None = None, temperature: float = 0.8, heartbeat: float = 10.0) -> str:
        msgs = [dict(m) for m in messages]
        if images: msgs[-1]["images"] = [base64.b64encode(open(p, "rb").read()).decode() for p in images]
        body = {"model": model or self.model, "messages": msgs, "stream": True, "options": {"num_ctx": self.num_ctx, "temperature": temperature}}
        if json_mode: body["format"] = "json"
        th = think or self.think
        if th and not images: body["think"] = th
        req = urllib.request.Request(f"{HOST}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
        self.calls += 1; t0 = time.time(); last = t0; content, thinking, tokens = [], 0, 0
        L.log("ollama", f"call #{self.calls} '{label}' -> {body['model']} (think={body.get('think')}, prompt={sum(len(m['content']) for m in msgs)} chars)")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                for raw in r:
                    if not raw.strip(): continue
                    d = json.loads(raw)
                    if "error" in d: raise OllamaError(d["error"])
                    m = d.get("message", {})
                    if m.get("content"): content.append(m["content"])
                    if m.get("thinking"): thinking += len(m["thinking"])
                    if d.get("done"): tokens = d.get("eval_count", 0)
                    if time.time() - last >= heartbeat:
                        last = time.time(); L.log("ollama", f"  ...'{label}' {last - t0:.0f}s elapsed, reasoning {thinking} chars, output {sum(map(len, content))} chars")
        except urllib.error.URLError as e:
            raise OllamaError(f"request failed: {e!r}")
        text = "".join(content); self.total_chars += len(text)
        L.log("ollama", f"call #{self.calls} '{label}' done in {time.time() - t0:.1f}s: reasoning {thinking} chars, output {len(text)} chars, {tokens} tokens")
        if not text.strip(): raise OllamaError("empty response")
        return text

def unload(client: "OllamaClient") -> None:
    """Free the model's RAM (keep_alive=0) before browser rendering; Ollama reloads it on the next call."""
    try:
        req = urllib.request.Request(f"{HOST}/api/generate", json.dumps({"model": client.model, "keep_alive": 0}).encode(), {"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=60).read(); L.log("ollama", f"unloaded {client.model} to free memory for rendering")
    except Exception as e:
        L.log("ollama", f"unload skipped ({e!r})")
