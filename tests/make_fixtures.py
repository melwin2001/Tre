"""Hand-written storyboards (no LLM) to test audio + rendering on three very different topics."""
import json, os
def ch(i,shirt,pants,hat="none",stripes=False): return dict(id=i,description=i,shirt=shirt,pants=pants,skin="#d9a47c",hair="#3a2618",hat=hat,stripes=stripes)
def sc(n,env,light,cam,fx,actors,objs,focus="center"):
    return dict(narration=n,environment=env,lighting=light,camera=cam,effect=fx,focus=focus,
        actors=[dict(id=a,slot=s,action=x) for a,s,x in actors], objects=[dict(type=t,slot=s,scale=k) for t,s,k in objs])
inmate=ch("inmate","#e0782a","#e0782a",stripes=True); guard=ch("guard","#2a3a5a","#1c2438","cap"); doc=ch("surgeon","#3f9a90","#3f9a90","surgical"); pat=ch("patient","#cfe0e8","#cfe0e8")
F={
"prison":([inmate,guard],[
 sc("They said nobody had ever escaped this prison.","prison_cell","night","push_in","none",[("inmate","center","look_around")],[("bunk","left",1),("toilet","back_right",1)]),
 sc("Every night, he studied the guard outside.","corridor","cold","medium","none",[("guard","right","walk"),("inmate","left","crouch")],[("bars","front",1)],"right"),
 sc("Then the alarm screamed, and he ran.","corridor","alarm","low","alarm",[("inmate","center","run"),("guard","back","run")],[("lamp","back_right",1)]),
 sc("One fence stood between him and freedom.","prison_yard","night","orbit","searchlight",[("inmate","center","climb")],[("fence","back",1)])]),
"cabg":([doc,pat],[
 sc("A blocked artery is starving this heart of blood.","body_interior","warm","push_in","blockage",[],[("heart","center",1.2)]),
 sc("Surgeons borrow a healthy vessel from elsewhere in your body.","operating_room","clinical","medium","none",[("surgeon","left","work"),("patient","center","lie")],[("or_table","center",1),("surgical_lamp","center",1),("monitor","back_right",1),("iv_stand","back_left",1)]),
 sc("They stitch it on, creating a path around the blockage.","body_interior","clinical","close","bypass_graft",[],[("heart","center",1.2)]),
 sc("Blood flows again, and the heart gets its oxygen back.","operating_room","clinical","orbit","bypass_graft",[("surgeon","right","raise_arms")],[("heart","center",1),("monitor","back_left",1)])]),
"space":([ch("pilot","#e8e8ee","#c8c8d0","astronaut")],[
 sc("A black hole begins with the death of a giant star.","space","night","push_in","none",[],[("star","center",1.4)]),
 sc("When its fuel runs out, the core collapses and the star explodes.","space","warm","wide","explosion",[],[("ringed_planet","back_left",.6),("star","back",.5)],"back"),
 sc("What remains pulls so hard that even light cannot leave.","space","night","orbit","none",[],[("black_hole","center",1.3)]),
 sc("Fly too close, and you would never come back.","space","cold","pan","none",[("pilot","front","raise_arms")],[("black_hole","back",1),("spacecraft","left",.7)],"back")])}
for name,(chars,scenes) in F.items():
    os.makedirs(f"out/{name}",exist_ok=True)
    json.dump(dict(title=name,topic=name,duration=20 if name!="prison" else 30,characters=chars,assets=[],scenes=scenes),open(f"out/{name}/storyboard.json","w"),indent=1)
