"""Planner wiring, retry limits and checks, with a stub in place of the model."""
import json, os, sys; sys.path.insert(0,"src"); os.environ["LOG_FILE"]="out/test_log.txt"
from plan import plan
from schema import validate
from quality import model_problems, trim
class Stub:
    def create_chat_completion(self, response_format, **kw):
        def make(s):
            if "enum" in s: return s["enum"][0]
            t=s["type"]
            if t=="object": return {k:make(v) for k,v in s["properties"].items()}
            if t=="array": return [make(s["items"]) for _ in range(min(max(s["minItems"],1),s["maxItems"]))]
            return {"string":"x","number":99,"integer":99,"boolean":False}[t]
        return {"choices":[{"message":{"content":json.dumps(make(response_format["schema"]))}}]}
for d,n in ((30,6),(45,8),(60,10)):
    sb=plan(Stub(),"anything",d,rounds=2); assert len(sb["scenes"])==n and sb["duration"]==d and sb["assets"]
box=lambda y:dict(pos=[0,y,0],size=[1,1,1],rot=[0,0,0],color="#111111")
assert model_problems([box(0),box(1),box(9)])
s={"scenes":[{"narration":"word "*60}]}; trim(s,10); assert len(s["scenes"][0]["narration"].split())<=14
bad=validate({"scenes":[{"narration":"hi","environment":"moon"}]}); assert bad["scenes"][0]["environment"]=="room"
print("planner tests OK")
