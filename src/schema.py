"""Shared vocabulary, JSON schemas and storyboard validation."""
import re
ENVS = ["prison_cell","corridor","prison_yard","operating_room","body_interior","space","ocean","city_street","room","lab","forest","desert","battlefield","mountains"]
OBJECTS = ["bars","bunk","toilet","fence","watchtower","door","heart","or_table","monitor","iv_stand","surgical_lamp","instruments","planet","ringed_planet","black_hole","star","spacecraft","ship","iceberg","building","house","tree","rock","car","desk","bookshelf","computer","chair","fire","tent","cannon","flag","wall","chest","book","lamp","crate","mountain","cloud"]
ACTIONS = ["idle","talk","walk","run","sit","point","raise_arms","crouch","climb","work","fall","look_around","lie"]
CAMERAS = ["wide","medium","close","low","overhead","orbit","push_in","pull_out","pan"]
SLOTS = ["center","left","right","back","back_left","back_right","front"]
LIGHTS = ["day","night","warm","cold","alarm","clinical","sunset"]
GROUNDS = ["grass","pitch","court","wood","tile","carpet","road","sand","snow","rock","water","none"]
LAYOUTS = ["single","row","rows","grid","circle","scatter"]
CROWDS = ["group","formation","rows","circle","scatter","line"]
SHAPES = ["box","sphere","cylinder","cone","torus"]
EFFECTS = ["none","rain","snow","dust","alarm","searchlight","bypass_graft","blockage","explosion"]
KINDS = ["human","child","robot","alien","creature"]
BUILDS = ["slim","average","broad"]
HAIR = ["short","long","bun","spiky","curly","bald"]
OUTFITS = ["casual","dress","coat","suit","apron","armor"]
ATTACH = ["head","face","torso","back","hand"]
SCORES = ["hook","clarity","flow","accuracy","visual"]
HATS = ["none","cap","surgical","helmet","astronaut","hood","crown","tophat"]

def S(**kw): return {"type":"object","properties":kw,"required":list(kw),"additionalProperties":False}
def A(item, lo, hi): return {"type":"array","items":item,"minItems":lo,"maxItems":hi}
STR = {"type":"string"}
def E(v): return {"type":"string","enum":v}
VEC = A({"type":"number"},3,3)

STORY_SCHEMA = lambda n: S(
    title=STR,
    characters=A(S(id=STR, description=STR, kind=E(KINDS), build=E(BUILDS), height={"type":"number"}, hair_style=E(HAIR), outfit=E(OUTFITS),
        shirt=STR, pants=STR, skin=STR, hair=STR, hat=E(HATS), stripes={"type":"boolean"},
        accessories=A(S(name=STR, attach=E(ATTACH)),0,3)),0,4),
    scenes=A(S(narration=STR, visual=STR),n,n))
CRITIC_SCHEMA = S(**{k:{"type":"integer"} for k in SCORES}, fixes=STR)

def SCENE_SCHEMA(char_ids):
    actor = S(id=E(char_ids or ["none"]), slot=E(SLOTS), action=E(ACTIONS))
    prop = S(name=STR, count={"type":"integer"}, layout=E(LAYOUTS), slot=E(SLOTS), height={"type":"number"})
    crowd = S(role=STR, count={"type":"integer"}, layout=E(CROWDS), slot=E(SLOTS), action=E(ACTIONS), shirt=STR, pants=STR)
    return S(place=E(["custom","space","ocean","body_interior"]), indoor={"type":"boolean"}, ground=E(GROUNDS), ground_color=STR, wall_color=STR, sky_top=STR, sky_horizon=STR, clutter=STR,
             landmarks=A(S(name=STR, height={"type":"number"}),0,4),
             lighting=E(LIGHTS), camera=E(CAMERAS), effect=E(EFFECTS),
             actors=A(actor,0,3 if char_ids else 0), crowds=A(crowd,0,4), props=A(prop,0,8), focus=E(SLOTS))

ASSET_SCHEMA = S(parts=A(S(shape=E(SHAPES), pos=VEC, size=VEC, rot=VEC, color=STR),3,18))

def key(name): return re.sub(r"[^a-z0-9]+","_",str(name).lower()).strip("_") or "thing"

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
        for k,allowed,d in (("kind",KINDS,"human"),("build",BUILDS,"average"),("hair_style",HAIR,"short"),("outfit",OUTFITS,"casual")): c[k]=pick(c.get(k),allowed,d)
        c["height"]=clamp(c.get("height"),.6,1.35,1); c["model"]=key(c.get("description") or c.get("id"))[:40]
        c["accessories"]=[dict(name=key(a.get("name")),attach=pick(a.get("attach"),ATTACH,"hand")) for a in c.get("accessories",[])][:3]
    for a in sb.setdefault("assets",[]):
        for p in a.get("parts",[]):
            p["shape"]=pick(p.get("shape"),SHAPES,"box"); p["color"]=color(p.get("color"))
            for k,lo,hi,d in (("pos",-3,3,0),("size",.05,3,.5),("rot",-3.15,3.15,0)):
                v=(list(p.get(k) or [])+[d]*3)[:3]; p[k]=[clamp(x,lo,hi,d) for x in v]
    ids={c["id"] for c in sb["characters"]}; assets={a["id"] for a in sb["assets"]}
    for s in sb["scenes"]:
        s["narration"]=str(s.get("narration","")).strip() or sb.get("title","...")
        if s.get("place"):
            s["environment"]=pick(s["place"],["custom","space","ocean","body_interior"],"custom")
            s["ground"]=pick(s.get("ground"),GROUNDS,"grass"); s["wall_color"]=color(s.get("wall_color"),"#a89880"); s["indoor"]=bool(s.get("indoor"))
        for k in ("sky_top","sky_horizon","ground_color"):
            if k in s: s[k]=color(s[k],None)
        cl=str(s.get("clutter") or "").strip(); s["clutter"]=key(cl) if cl and cl.lower() not in ("none","empty","nothing") else ""
        s["landmarks"]=[dict(name=key(l.get("name")),height=clamp(l.get("height"),2,12,5)) for l in s.get("landmarks",[])][:4]
        for pr in s.setdefault("props",[]):
            pr["name"]=key(pr.get("name")); pr["layout"]=pick(pr.get("layout"),LAYOUTS,"single"); pr["slot"]=pick(pr.get("slot"),SLOTS,"back")
            pr["count"]=int(clamp(pr.get("count"),1,30,1)); pr["height"]=clamp(pr.get("height"),.15,6,1)
        for cr in s.setdefault("crowds",[]):
            cr["layout"]=pick(cr.get("layout"),CROWDS,"group"); cr["slot"]=pick(cr.get("slot"),SLOTS,"back"); cr["action"]=pick(cr.get("action"),ACTIONS,"idle")
            cr["count"]=int(clamp(cr.get("count"),1,22,1)); cr["shirt"]=color(cr.get("shirt"),"#46618c"); cr["pants"]=color(cr.get("pants"),"#33333d")
        for k,allowed,d in (("environment",ENVS+["custom"],"room"),("lighting",LIGHTS,"warm"),("camera",CAMERAS,"medium"),("effect",EFFECTS,"none"),("focus",SLOTS,"center")):
            s[k]=pick(s.get(k),allowed,d)
        s["actors"]=[a for a in s.get("actors",[]) if a.get("id") in ids]
        for a in s["actors"]: a["slot"]=pick(a.get("slot"),SLOTS,"center"); a["action"]=pick(a.get("action"),ACTIONS,"idle")
        s["objects"]=[o for o in s.get("objects",[]) if o.get("type") in OBJECTS or o.get("type") in assets]
        for o in s["objects"]: o["slot"]=pick(o.get("slot"),SLOTS,"back"); o["scale"]=clamp(o.get("scale"),.3,2.5,1)
    return sb
