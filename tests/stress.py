"""Every environment/object/action/effect/camera/hat once, to catch renderer crashes."""
import json, os, sys; sys.path.insert(0,"src")
from schema import *
os.makedirs("out/stress",exist_ok=True); n=len(OBJECTS)
chars=[dict(id=h,description=h,hat=h) for h in HATS]
asset=dict(id="trophy",description="cup",parts=[dict(shape=s,pos=[0,i*.4,0],size=[.6,.4,.6],rot=[0,0,0],color="#e0b030") for i,s in enumerate(SHAPES)])
pick=lambda l,i:l[i%len(l)]
scenes=[dict(narration="test",environment=pick(ENVS,i),lighting=pick(LIGHTS,i),camera=pick(CAMERAS,i),effect=pick(EFFECTS,i),focus="center",
  actors=[dict(id=pick(HATS,i),slot="left",action=pick(ACTIONS,i))],objects=[dict(type=(OBJECTS+["trophy"])[i],slot="center",scale=1)]) for i in range(n+1)]
sb=validate(dict(title="s",duration=n+1,characters=chars,assets=[asset],scenes=scenes))
json.dump(sb,open("out/stress/storyboard.json","w"))
json.dump(dict(fps=24,scenes=[dict(start=i,end=i+1,speech_start=i,speech_end=i+1) for i in range(n+1)]),open("out/stress/timeline.json","w"))
