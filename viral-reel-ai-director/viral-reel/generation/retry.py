"""Bounded retry loop: call the model, parse JSON, validate; on failure tell the model exactly what was wrong. Never loops forever."""
import json, re, time
from . import log as L

class PlanError(RuntimeError): pass

def extract_json(text: str):
    t = text.strip()
    t = re.sub(r"^```(?:json)?|```$", "", t, flags=re.M).strip()
    try: return json.loads(t)
    except json.JSONDecodeError: pass
    a, b = t.find("{"), t.rfind("}")
    if a >= 0 and b > a: return json.loads(t[a:b + 1])
    raise ValueError("no JSON object found in reply")

def structured_call(client, label: str, messages: list[dict], validate, attempts: int = 3, **kw):
    """validate(raw_obj) -> (result, errors, warnings). Retries with feedback when errors is non-empty. Returns (result, warnings)."""
    msgs = list(messages); last_err = "no attempt"
    for i in range(1, attempts + 1):
        L.log("plan", f"{label}: attempt {i}/{attempts}")
        try:
            text = client.chat(msgs, f"{label}#{i}", **kw)
            raw = extract_json(text)
            result, errors, warnings = validate(raw)
        except Exception as e:  # network/JSON/parse problems
            last_err = f"{type(e).__name__}: {e}"; L.warn("plan", f"{label}: attempt {i} failed: {last_err}")
            if type(e).__name__ == "OllamaError": time.sleep(3 * i)   # server hiccup / restart: back off a little
            msgs = msgs + [{"role": "user", "content": f"Your last reply could not be used ({last_err}). Reply again with ONE complete valid JSON object only."}]
            continue
        for w in warnings: L.log("plan", f"{label}: auto-fixed: {w}")
        if not errors:
            L.log("plan", f"{label}: OK" + (f" ({len(warnings)} auto-fixes)" if warnings else ""))
            return result, warnings
        last_err = "; ".join(errors[:6]); L.warn("plan", f"{label}: attempt {i} invalid: {last_err}")
        msgs = msgs + [{"role": "assistant", "content": json.dumps(raw)[:6000]},
                       {"role": "user", "content": "Problems found:\n- " + "\n- ".join(errors[:10]) + "\nFix them and reply with the complete corrected JSON object only."}]
    raise PlanError(f"{label}: gave up after {attempts} attempts ({last_err})")
