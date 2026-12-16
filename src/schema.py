"""Shared vocabulary, JSON schemas and storyboard validation."""
import re
ENVS = ["prison_cell","corridor","prison_yard","operating_room","body_interior","space","ocean","city_street","room","lab","forest","desert","battlefield","mountains"]
OBJECTS = ["bars","bunk","toilet","fence","watchtower","door","heart","or_table","monitor","iv_stand","surgical_lamp","instruments","planet","ringed_planet","black_hole","star","spacecraft","ship","iceberg","building","house","tree","rock","car","desk","bookshelf","computer","chair","fire","tent","cannon","flag","wall","chest","book","lamp","crate","mountain","cloud"]
ACTIONS = ["idle","talk","walk","run","sit","point","raise_arms","crouch","climb","work","fall","look_around","lie"]
CAMERAS = ["wide","medium","close","low","overhead","orbit","push_in","pull_out","pan"]
SLOTS = ["center","left","right","back","back_left","back_right","front"]
LIGHTS = ["day","night","warm","cold","alarm","clinical","sunset"]
SHAPES = ["box","sphere","cylinder","cone","torus"]
EFFECTS = ["none","rain","snow","dust","alarm","searchlight","bypass_graft","blockage","explosion"]
HATS = ["none","cap","surgical","helmet","astronaut","hood","crown","tophat"]

def S(**kw): return {"type":"object","properties":kw,"required":list(kw),"additionalProperties":False}
def A(item, lo, hi): return {"type":"array","items":item,"minItems":lo,"maxItems":hi}
STR = {"type":"string"}
def E(v): return {"type":"string","enum":v}
VEC = A({"type":"number"},3,3)

STORY_SCHEMA = lambda n: S(
    title=STR,
    characters=A(S(id=STR, description=STR, shirt=STR, pants=STR, skin=STR, hair=STR, hat=E(HATS), stripes={"type":"boolean"}),0,4),
    assets=A(S(id=STR, description=STR, parts=A(S(shape=E(SHAPES), pos=VEC, size=VEC, rot=VEC, color=STR),1,10)),0,4),
    scenes=A(S(narration=STR, visual=STR),n,n))

def SCENE_SCHEMA(char_ids, asset_ids):
    actor = S(id=E(char_ids or ["none"]), slot=E(SLOTS), action=E(ACTIONS))
    return S(environment=E(ENVS), lighting=E(LIGHTS), camera=E(CAMERAS), effect=E(EFFECTS),
             actors=A(actor,0,3 if char_ids else 0),
             objects=A(S(type=E(OBJECTS+asset_ids), slot=E(SLOTS), scale={"type":"number"}),1,6),
             focus=E(SLOTS))

def color(c, default="#888888"):
    return c if isinstance(c,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",c) else default

def clamp(v, lo, hi, d):
    try: return max(lo, min(hi, float(v)))
    except (TypeError, ValueError): return d

def validate(sb):
    """Repair a storyboard in place so the renderer never receives bad values."""
    if not sb.get("scenes"): raise ValueError("storyboard has no scenes")
    pick = lambda v, allowed, d: v if v in allowed else d
    for c in sb.setdefault("characters",[]):
        for k,d in (("shirt","#46618c"),("pants","#33333d"),("skin","#d9a47c"),("hair","#3a2618")): c[k]=color(c.get(k),d)
        c["hat"]=pick(c.get("hat"),HATS,"none")
    for a in sb.setdefault("assets",[]):
        for p in a.get("parts",[]):
            p["shape"]=pick(p.get("shape"),SHAPES,"box"); p["color"]=color(p.get("color"))
            for k,lo,hi,d in (("pos",-3,3,0),("size",.05,3,.5),("rot",-3.15,3.15,0)):
                v=(list(p.get(k) or [])+[d]*3)[:3]; p[k]=[clamp(x,lo,hi,d) for x in v]
    ids={c["id"] for c in sb["characters"]}; assets={a["id"] for a in sb["assets"]}
    for s in sb["scenes"]:
        s["narration"]=str(s.get("narration","")).strip() or sb.get("title","...")
        for k,allowed,d in (("environment",ENVS,"room"),("lighting",LIGHTS,"warm"),("camera",CAMERAS,"medium"),("effect",EFFECTS,"none"),("focus",SLOTS,"center")):
            s[k]=pick(s.get(k),allowed,d)
        s["actors"]=[a for a in s.get("actors",[]) if a.get("id") in ids]
        for a in s["actors"]: a["slot"]=pick(a.get("slot"),SLOTS,"center"); a["action"]=pick(a.get("action"),ACTIONS,"idle")
        s["objects"]=[o for o in s.get("objects",[]) if o.get("type") in OBJECTS or o.get("type") in assets]
        for o in s["objects"]: o["slot"]=pick(o.get("slot"),SLOTS,"back"); o["scale"]=clamp(o.get("scale"),.3,2.5,1)
    return sb
