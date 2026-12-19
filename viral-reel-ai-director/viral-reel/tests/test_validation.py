#!/usr/bin/env python3
"""Fast unit tests (no GPU, no browser): validation, safety limits, expression sandbox, terrain port, QC checks. Run: python3 tests/test_validation.py"""
import copy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "fixtures"))
from generation import validation as V
from quality import scene_checks as C
from quality.terrain import height_fn

OS = {"id": "s1", "purpose": "", "renderer": "cinematic3d", "duration": 5.0, "narration": "Hello there.", "caption": "HI", "idea": ""}
CTX = {"outline_scene": OS, "char_ids": {"ana"}, "char_variants": {"ana": ["rain"]}, "prefabs": {"tree": {"shape": "cone"}}, "facts_numbers": None}
GOOD = {"objects": [{"shape": "box", "size": [1, 1, 1]}], "camera": {"shots": [{"start": 0, "end": 5, "from": [0, 2, 8], "look_at": [0, 1, 0]}]}}
def scene(**kw): d = copy.deepcopy(GOOD); d.update(kw); return V.normalize_scene(d, CTX)
n = 0
def ok(cond, msg):
    global n; n += 1
    if not cond: print("FAIL:", msg); sys.exit(1)

# expression sandbox: only math is accepted
for good in ("sin(t*3)*0.2", "clamp(t/2,0,1)^2", "mix(0,1,p)+noise(t)", "-t%3"): ok(V.check_expr(good) is None, f"accept {good}")
for bad in ("__import__('os')", "window.alert(1)", "t.constructor", "eval(1)", "sin(", "a+1", "1;2", "x=1", "`t`", "t[0]"): ok(V.check_expr(bad) is not None, f"reject {bad}")
# node normalisation
sc, e, w = scene(objects=[{"shape": "dragon"}, {"shape": "cube", "size": [2], "material": {"color": "notacolor"}}, {"shape": "ref", "ref": "nope"}, {"shape": "ref", "ref": "tree"}])
ok([o["shape"] for o in sc["objects"]] == ["box", "ref"] and not e, "unknown shapes dropped, aliases mapped, bad prefab dropped"); ok(any("colour" in x for x in w), "bad colour reported")
sc, e, w = scene(objects=[{"shape": "box", "anim": {"position.y": "os.system('x')", "rotation.y": "t*30", "color": "t"}}]); ok(sc["objects"][0]["anim"] == {"rotation.y": "t*30"}, "hostile anim dropped, valid kept")
sc, e, w = scene(objects=[{"shape": "box", "position": [1e12, float("nan"), "x"], "size": [-5, 1e9, "a"]}]); ok(abs(sc["objects"][0]["position"][0]) <= 2000 and sc["objects"][0]["size"][0] > 0, "numbers clamped/sanitised")
sc, e, w = scene(objects=[{"shape": "group", "children": [{"shape": "box"}] * 80} for _ in range(12)]); ok(any("too many nodes" in x for x in e), "node budget enforced")
sc, e, w = scene(objects=[{"shape": "box", "repeat": {"count": 10 ** 9}}]); ok(sc["objects"][0]["repeat"]["count"] == 2000, "repeat count capped")
# characters
sc, e, w = scene(characters=[{"ref": "bob", "position": [0, 0, 0]}]); ok(e and "unknown character" in e[0], "unknown character is a hard error")
sc, e, w = scene(characters=[{"ref": "ana", "position": [0, 0, 0], "action": "moonwalk", "outfit": {"top": "red"}, "variant": "nope"}]); ok(not e and sc["characters"][0]["action"] == "idle" and "variant" not in sc["characters"][0], "bad action/variant fixed")
ok(any("overrides ignored" in x for x in w), "appearance overrides ignored (continuity)")
# camera
sc, e, w = scene(camera={"shots": [{"start": 0, "end": 1, "from": [0, 1, 1]}, {"start": 3, "end": 4, "from": [0, 1, 1]}]}); s = sc["camera"]["shots"]; ok(s[0]["start"] == 0 and abs(s[-1]["end"] - 5) < 1e-6 and s[0]["end"] == s[1]["start"], "shots tile the scene")
sc, e, w = scene(camera={}); ok(len(sc["camera"]["shots"]) == 1, "default camera")
# empty scene / overlay / facts
sc, e, w = V.normalize_scene({"camera": {}}, CTX); ok(any("empty scene" in x for x in e), "empty 3D scene rejected")
c2 = dict(CTX, outline_scene=dict(OS, renderer="infographic")); sc, e, w = V.normalize_scene({}, c2); ok(any("overlay" in x for x in e), "infographic needs overlay")
c3 = dict(c2, facts_numbers={20000.0}); sc, e, w = V.normalize_scene({"overlay": {"kind": "counter", "items": [{"label": "x", "value": 999}]}}, c3); ok(any("not in the supplied facts" in x for x in e), "numbers must come from facts")
sc, e, w = V.normalize_scene({"overlay": {"kind": "counter", "items": [{"label": "x", "value": 20000}]}}, c3); ok(not e, "fact numbers accepted")
# terrain port reproduces the TypeScript engine (reference values taken from the real TS code)
h = height_fn({"size": [220, 220], "seed": 3, "height": 14, "frequency": 0.035, "octaves": 5, "ridged": True, "flatten": [{"center": [0, 0], "radius": 7, "height": 6}], "river": {"path": [[-60, -90], [-20, -50], [10, -70], [60, -100]], "width": 7, "depth": 3}, "water_level": -1.2})
ok(abs(h(0, 0) - 6.0) < 1e-9, "terrain flatten plateau"); ok(abs(h(3.3, -7.7) - 9.56) < 0.01, "terrain port matches TS (ridged fbm)")
# QC: occlusion / out of frame
fx = copy.deepcopy(GOOD); fx.update({"id": "s1", "renderer": "cinematic3d", "duration": 5, "narration": "x y", "characters": [{"ref": "ana", "position": [30, 0, 0], "action": "idle"}], "focus": "ana"})
fx, _, _ = V.normalize_scene(fx, CTX); iss = C.check_scene(fx); ok(any(i["code"] == "subject_out_of_frame" for i in iss), "subject outside portrait frame detected")
print(f"all {n} checks passed")
