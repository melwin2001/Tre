import json
import os
import re
import urllib.request
import urllib.error
from typing import Any, Dict, List, Optional


def _extract_balanced_json(text: str) -> Optional[str]:
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    in_str = False
    escape = False
    for i in range(start, len(text)):
        ch = text[i]
        if escape:
            escape = False
            continue
        if ch == "\\":
            escape = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if in_str:
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return text[start:]


def _repair_json_text(raw: str) -> str:
    """Fix common LLM JSON syntax slips: trailing commas, missing commas between lines/items."""
    s = raw.strip()
    # Strip markdown fences if present
    s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*```$", "", s)
    # Remove trailing commas before } or ]
    s = re.sub(r",\s*([}\]])", r"\1", s)
    # Insert missing comma between closing brace/bracket/quote/number and next key/object/array
    s = re.sub(r'([}\]"0-9])\s*\n(\s*["{\[])', r"\1,\n\2", s)
    return s


def parse_llm_json(text: str) -> Dict[str, Any]:
    candidate = _extract_balanced_json(text)
    if not candidate:
        raise ValueError(f"Model did not return JSON. Raw snippet: {text[:240]!r}")
    try:
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    repaired = _repair_json_text(candidate)
    # If output was truncated mid-stream, try closing open braces/brackets
    open_braces = repaired.count("{") - repaired.count("}")
    open_brackets = repaired.count("[") - repaired.count("]")
    if open_brackets > 0:
        repaired += "]" * open_brackets
    if open_braces > 0:
        repaired += "}" * open_braces
    repaired = re.sub(r",\s*([}\]])", r"\1", repaired)

    parsed = json.loads(repaired)
    if not isinstance(parsed, dict):
        raise ValueError(f"Parsed JSON root was not an object: {type(parsed).__name__}")
    return parsed


class OllamaClient:
    """Client for a local Ollama server using streaming + resilient JSON parsing."""

    def __init__(
        self,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 900,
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
        num_predict: int = 2048,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "model": self.model,
            "stream": True,
            "think": think,
            "options": {
                "temperature": temperature,
                "num_predict": num_predict,
            },
            "messages": messages,
        }
        if schema is not None:
            body["format"] = schema

        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        chunks: List[str] = []
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    event = json.loads(line)
                    msg = event.get("message") or {}
                    piece = msg.get("content", "")
                    if piece:
                        chunks.append(piece)
                    if event.get("done"):
                        break
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama request failed ({self.base_url}): {exc}") from exc

        full_text = "".join(chunks)
        return parse_llm_json(full_text)

    def is_available(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.base_url}/api/tags", timeout=5) as resp:
                return resp.status == 200
        except Exception:
            return False
