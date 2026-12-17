import json
import os
import urllib.request
import urllib.error
from typing import Any, Dict, List, Optional


class OllamaClient:
    """Thin client for a local Ollama server (no paid APIs)."""

    def __init__(
        self,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 3600,
    ) -> None:
        self.model = model or os.environ.get("OLLAMA_MODEL", "gpt-oss:20b")
        self.base_url = (base_url or os.environ.get("OLLAMA_URL", "http://localhost:11434")).rstrip("/")
        self.timeout = timeout

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        schema: Optional[Dict[str, Any]] = None,
        think: str = "low",
        temperature: float = 0.7,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "model": self.model,
            "stream": False,
            "think": think,
            "options": {"temperature": temperature},
            "messages": messages,
        }
        if schema is not None:
            body["format"] = schema

        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama request failed ({self.base_url}): {exc}") from exc

        text = payload.get("message", {}).get("content", "")
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end < start:
            raise ValueError(f"Model did not return JSON. Raw snippet: {text[:240]!r}")
        return json.loads(text[start : end + 1])

    def is_available(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.base_url}/api/tags", timeout=5) as resp:
                return resp.status == 200
        except Exception:
            return False
