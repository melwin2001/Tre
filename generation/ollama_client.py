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


def _repair_json_state_machine(raw: str) -> str:
    """Walk JSON characters respecting strings/escapes to fix missing commas & trailing commas."""
    s = raw.strip()
    s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*```$", "", s)

    out: List[str] = []
    in_str = False
    escape = False
    last_tok = "open"
    n = len(s)
    i = 0

    def next_non_ws(idx: int) -> Optional[str]:
        while idx < n and s[idx].isspace():
            idx += 1
        return s[idx] if idx < n else None

    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
                last_tok = "val"
            i += 1
            continue

        if ch.isspace():
            out.append(ch)
            i += 1
            continue

        if ch == '"':
            if last_tok == "val":
                out.append(",")
            in_str = True
            out.append(ch)
            i += 1
            continue

        if ch in "{[":
            if last_tok == "val":
                out.append(",")
            out.append(ch)
            last_tok = "open"
            i += 1
            continue

        if ch in "}]":
            j = len(out) - 1
            while j >= 0 and out[j].isspace():
                j -= 1
            if j >= 0 and out[j] == ",":
                out[j] = ""
            out.append(ch)
            last_tok = "val"
            i += 1
            continue

        if ch == ":":
            out.append(ch)
            last_tok = "colon"
            i += 1
            continue

        if ch == ",":
            nxt = next_non_ws(i + 1)
            if nxt in ("}", "]"):
                i += 1
                continue
            out.append(ch)
            last_tok = "comma"
            i += 1
            continue

        m = re.match(r"^(?:-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false|null)", s[i:])
        if m:
            if last_tok == "val":
                out.append(",")
            token = m.group(0)
            out.append(token)
            last_tok = "val"
            i += len(token)
            continue

        out.append(ch)
        i += 1

    repaired = "".join(out)
    open_braces = repaired.count("{") - repaired.count("}")
    open_brackets = repaired.count("[") - repaired.count("]")
    if open_brackets > 0:
        repaired += "]" * open_brackets
    if open_braces > 0:
        repaired += "}" * open_braces
    repaired = re.sub(r",\s*([}\]])", r"\1", repaired)
    return repaired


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

    repaired = _repair_json_state_machine(candidate)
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
        num_predict: int = 3072,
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
