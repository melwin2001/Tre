"""Two open-ended topics: crowds, repeated props and objects designed from parts."""
import json, os, sys; sys.path.insert(0,"src")
from schema import validate
def box(p,s,c): return dict(shape="box",pos=p,size=s,rot=[0,0,0],color=c)
ball=dict(id="football",description="",parts=[dict(shape="sphere",pos=[0,1,0],size=[2,2,2],rot=[0,0,0],color="#f4f4f4"),
  box([0,1,.95],[.6,.6,.1],"#151515"),box([0,1.9,.4],[.5,.2,.5],"#151515")])
cup=dict(id="cupboard",description="",parts=[box([0,1,0],[1.4,2,.6],"#8a5a32"),box([-.34,1,.32],[.62,1.8,.04],"#a06c3e"),
  box([.34,1,.32],[.62,1.8,.04],"#a06c3e"),box([-.08,1,.36],[.06,.25,.06],"#e0c060"),box([.08,1,.36],[.06,.25,.06],"#e0c060")])
def sc(n,**kw): return dict(dict(narration=n,place="custom",indoor=False,ground="grass",wall_color="#a89880",lighting="day",camera="medium",effect="none",actors=[],crowds=[],props=[],focus="center"),**kw)
def crowd(role,n,layout,shirt,action="idle",slot="back"): return dict(role=role,count=n,layout=layout,slot=slot,action=action,shirt=shirt,pants="#f0f0f0")
def prop(name,n,layout,slot,h): return dict(name=name,count=n,layout=layout,slot=slot,height=h)
librarian=dict(id="librarian",description="",shirt="#6a3a6a",pants="#33333d",skin="#d9a47c",hair="#777777",hat="none",stripes=False)
topics={
 "football":([],[ball],sc("Twenty two players, one ball.",ground="pitch",crowds=[crowd("red",11,"formation","#c02828","run"),crowd("blue",11,"formation","#2848c0")],props=[prop("football",1,"single","center",.45)])),
 "library":([librarian],[cup],sc("The librarian remembered every single book.",indoor=True,ground="wood",lighting="warm",actors=[dict(id="librarian",slot="center",action="talk")],
   props=[prop("bookshelf",6,"rows","back",2.8),prop("cupboard",2,"row","back",2.4),prop("desk",1,"single","front",1),prop("book",3,"row","front",.35),prop("chair",2,"row","left",1.2)]))}
for name,(chars,assets,scene) in topics.items():
    os.makedirs(f"out/{name}",exist_ok=True)
    json.dump(validate(dict(title=name,duration=4,characters=chars,assets=assets,scenes=[scene])),open(f"out/{name}/storyboard.json","w"))
    json.dump(dict(fps=24,scenes=[dict(start=0,end=4,speech_start=0,speech_end=3.5)]),open(f"out/{name}/timeline.json","w"))
