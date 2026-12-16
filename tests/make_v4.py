"""Hand-written v4 scene (no model): creature, robot, child, accessories, landmarks, clutter."""
import json, os, sys; sys.path.insert(0,"src")
from schema import validate
def p(shape,pos,size,c,rot=(0,0,0)): return dict(shape=shape,pos=pos,size=size,rot=list(rot),color=c)
A=lambda i,parts: dict(id=i,description=i,parts=parts)
assets=[A("camel",[p("box",[0,1.1,0],[.8,.7,1.6],"#c8955a"),p("sphere",[0,1.6,-.1],[.7,.7,.7],"#b8854a"),p("box",[0,1.6,.85],[.3,.9,.3],"#c8955a"),p("box",[0,2.05,1.05],[.38,.35,.6],"#c8955a")]+[p("cylinder",[x,.45,z],[.2,.9,.2],"#a8753a") for x in (-.3,.3) for z in (-.6,.6)]),
 A("pyramid",[p("cone",[0,1,0],[3,2,3],"#d8b070",(0,.78,0))]), A("palm_tree",[p("cylinder",[0,1,0],[.25,2,.25],"#8a6030")]+[p("box",[x,2,z],[abs(x)*2+.3,.1,abs(z)*2+.3],"#2f7a3a") for x,z in ((-.5,0),(.5,0),(0,.5),(0,-.5))]),
 A("pebble",[p("sphere",[0,.5,0],[1,1,1],"#9a7a50")]), A("scroll",[p("cylinder",[0,1,0],[.3,1.6,.3],"#f0e0b0",(0,0,1.57)),p("torus",[.7,1,0],[.4,.4,.4],"#a02828",(0,1.57,0))])]
chars=[dict(id="camel",description="camel",kind="creature"),dict(id="bot",kind="robot",shirt="#9098a8",skin="#c0c8d0",accessories=[dict(name="scroll",attach="hand")]),
 dict(id="kid",kind="child",hair_style="curly",shirt="#d04040",outfit="dress")]
scene=dict(narration="A camel, a robot and a child walked to the pyramids.",place="custom",indoor=False,ground="sand",ground_color="#d8b878",sky_top="#3a78c8",sky_horizon="#f4d8a0",
 lighting="day",camera="medium",effect="none",focus="center",clutter="pebble",landmarks=[dict(name="pyramid",height=8),dict(name="pyramid",height=5),dict(name="palm_tree",height=4)],
 actors=[dict(id="camel",slot="left",action="talk"),dict(id="bot",slot="center",action="talk"),dict(id="kid",slot="right",action="raise_arms")],crowds=[],props=[])
os.makedirs("out/v4",exist_ok=True)
json.dump(validate(dict(title="Desert Friends",duration=4,seed=5,characters=chars,assets=assets,scenes=[scene])),open("out/v4/storyboard.json","w"))
json.dump(dict(fps=24,scenes=[dict(start=0,end=4,speech_start=0,speech_end=3.5)]),open("out/v4/timeline.json","w"))
