"""Planner wiring and repair logic, with a stub in place of the model."""
import json, sys; sys.path.insert(0,"src")
from plan import plan
from schema import validate
class Stub:
    def create_chat_completion(self, response_format, **kw):
        def make(s):
            if "enum" in s: return s["enum"][0]
            t=s["type"]
            if t=="object": return {k:make(v) for k,v in s["properties"].items()}
            if t=="array": return [make(s["items"]) for _ in range(min(max(s["minItems"],1),s["maxItems"]))]
            return {"string":"x","number":99,"boolean":False}[t]
        return {"choices":[{"message":{"content":json.dumps(make(response_format["json_schema"] if "json_schema" in response_format else response_format["schema"]))}}]}
for d,n in ((30,6),(45,8),(60,10)):
    sb=plan(Stub(),"anything",d); assert len(sb["scenes"])==n and sb["duration"]==d
bad=validate({"scenes":[{"narration":"hi","environment":"moon","objects":[{"type":"nope"}]}]})
assert bad["scenes"][0]["environment"]=="room" and bad["scenes"][0]["objects"]==[]
print("planner tests OK")
