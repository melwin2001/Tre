from _dsl import *

OUTLINE = {
  "title": "Four Friends of Larch Hill", "genre": "warm adventure", "style_category": "fiction",
  "visual_style": "stylized low-poly 3D animation with cinematic lighting", "tone": "cozy, adventurous, hopeful",
  "logline": "Four friends who share a cabin in the hills face a storm together and find that home is each other.",
  "music_mood": "warm", "voice": "calm",
  "scenes": [
    {"id": "s1", "purpose": "hook + establish world", "renderer": "cinematic3d", "duration": 5.5, "narration": "Four friends. One cabin. A hill that hides a secret.", "caption": "A HILL WITH A SECRET", "idea": "aerial reveal of range, forest and cabin at dawn"},
    {"id": "s2", "purpose": "introduce friends", "renderer": "cinematic3d", "duration": 6, "narration": "Every morning starts the same way, with Maya burning the pancakes.", "caption": "MORNING IN THE CABIN", "idea": "interior breakfast, four designed characters"},
    {"id": "s3", "purpose": "adventure", "renderer": "cinematic3d", "duration": 6, "narration": "Today they follow the river up the mountain trail.", "caption": "UP THE TRAIL", "idea": "forest trail, river crossing, tracking camera"},
    {"id": "s4", "purpose": "conflict", "renderer": "cinematic3d", "duration": 5.5, "narration": "Then the sky turns black, and the storm comes fast.", "caption": "THE STORM", "idea": "rain, lightning, running"},
    {"id": "s5", "purpose": "emotional low", "renderer": "cinematic3d", "duration": 5.5, "narration": "By the fire, nobody is afraid anymore.", "caption": "TOGETHER", "idea": "campfire at night, orbit"},
    {"id": "s6", "purpose": "payoff", "renderer": "cinematic3d", "duration": 5.5, "narration": "And at sunrise, they see the valley they were looking for all along.", "caption": "HOME", "idea": "sunrise overlook finale"}]}

def person(id, name, role, height, build, head, skin, hair, hcol, top, bottom, shoes, style, acc, variants=None, eyes="#3a2a1a", accent=None, gx="neutral"):
    o = {"top": top, "bottom": bottom, "shoes": shoes, "style": style}
    if accent: o["accent"] = accent
    return {"id": id, "name": name, "role": role, "personality": role, "description": f"{name}, {hair} hair, {style}", "body": {"height": height, "build": build, "head": head, "gender_expression": gx},
            "skin": skin, "eyes": eyes, "hair": {"style": hair, "color": hcol}, "outfit": o, "accessories": acc, "variants": variants or {}}
CHARACTERS = [
  person("maya", "Maya", "the impulsive cook", 1.66, 1.0, 1.05, "#e8b88f", "ponytail", "#b5381e", "#4f8a4b", "#3b4a6b", "#5a3b25", "jacket", ["backpack"], {"storm": {"top": "#e0a800", "style": "raincoat"}}, accent="#2f5d34", gx="feminine"),
  person("jonas", "Jonas", "the quiet navigator", 1.86, 1.15, 1.0, "#8d5a3b", "short", "#1d1410", "#8a5a34", "#2b2b33", "#1a1a1a", "coat", ["glasses", "beard", "cap"], {"storm": {"top": "#2e4a78", "style": "raincoat"}}, accent="#2e4a78", gx="masculine"),
  person("priya", "Priya", "the dreamer", 1.7, 0.9, 1.0, "#c98a5e", "long", "#120c0a", "#d9a3c2", "#3a3f5c", "#7a4a2a", "sweater", ["scarf"], {"storm": {"top": "#e8c500", "style": "raincoat"}}, accent="#8e3a5a", gx="feminine"),
  person("leo", "Leo", "the youngest, always laughing", 1.45, 0.85, 1.25, "#f1cba5", "curly", "#6b3f1d", "#3a78c2", "#55633a", "#2a2a2a", "hoodie", [], {"storm": {"top": "#c23a3a", "style": "raincoat"}}, eyes="#2d5a8a", gx="neutral"),
]
WOOD, DARK = "#8a5a34", "#4a2f1a"
PREFABS = {
  "pine": G([N("cylinder", [0.14, 0.22, 1.6], [0, 0.8, 0], "#5a3b25"), N("cone", [1.3, 2.2], [0, 2.5, 0], "#2f6b3a", flat=True), N("cone", [1.0, 1.9], [0, 3.6, 0], "#37783f", flat=True), N("cone", [0.7, 1.5], [0, 4.6, 0], "#3f8a47", flat=True)]),
  "cabin": G([
    N("box", [6, 3, 5], [0, 1.5, 0], WOOD), N("extrude", [5.8], [0, 3, 0], "#6b2f22", profile=[[-3.5, 0], [3.5, 0], [0, 2.3]]),
    N("box", [1.1, 2.1, 0.12], [0, 1.05, 2.53], DARK), N("box", [1.1, 1.0, 0.1], [-1.9, 1.8, 2.52], "#ffd27a", emissive="#ffb347", emissive_intensity=1.2),
    N("box", [1.1, 1.0, 0.1], [1.9, 1.8, 2.52], "#ffd27a", emissive="#ffb347", emissive_intensity=1.2), N("box", [0.7, 2.2, 0.7], [1.8, 4.0, -1], "#7d7d7d"),
    N("box", [7, 0.2, 1.6], [0, 0.1, 3.4], "#6e4a2a")]),
  "campfire": G([N("sphere", [0.22], None, "#6f6f6f", repeat={"count": 9, "layout": "ring", "radius": 0.85, "seed": 3}, position=[0, 0.12, 0]),
                 N("cylinder", [0.09, 0.09, 1.2], [0, 0.18, 0], "#4a2f1a", rot=[0, 0, 80]), N("cylinder", [0.09, 0.09, 1.2], [0, 0.2, 0], "#3d2615", rot=[0, 90, 80]), N("cylinder", [0.09, 0.09, 1.2], [0, 0.22, 0], "#52341d", rot=[0, 45, 80])]),
  "rock": N("sphere", [1.0, 0.6, 0.8], None, "#74706a", flat=True),
  "lantern": G([N("cylinder", [0.12, 0.12, 0.3], [0, 0, 0], "#222"), N("sphere", [0.1], [0, 0.0, 0], "#ffd27a", emissive="#ffb347", emissive_intensity=2.5)], anim={"position.y": "sin(t*2)*0.05", "rotation.z": "sin(t*1.7)*6"}),
  "table": G([N("box", [3.2, 0.12, 1.5], [0, 0.95, 0], "#a8754a")] + [N("box", [0.14, 0.95, 0.14], [x, 0.47, z], "#7a5130") for x in (-1.4, 1.4) for z in (-0.6, 0.6)]),
  "stool": G([N("cylinder", [0.28, 0.28, 0.08], [0, 0.5, 0], "#9a6a3e"), N("cylinder", [0.05, 0.05, 0.5], [0, 0.25, 0], "#6e4a2a")]),
  "pancakes": G([N("cylinder", [0.3, 0.3, 0.05], [0, 0.04 + i * 0.05, 0], "#d99a4a") for i in range(4)] + [N("cylinder", [0.32, 0.32, 0.02], [0, 0.0, 0], "#f2f2f2")]),
  "log_bridge": G([N("cylinder", [0.28, 0.28, 7], [0, 0.0, 0], "#6a4528", rot=[0, 0, 90])]),
}

def sky_dawn(): return {"top": "#4f6fb0", "bottom": "#ffc58a", "sun": {"azimuth": 150, "elevation": 7, "color": "#ffb066", "intensity": 2.6, "size": 110}, "clouds": {"count": 14, "height": 70, "opacity": 0.8, "color": "#ffe3c8", "area": 400, "speed": 1.5}}
TERR = lambda **k: {"size": [220, 220], "resolution": 110, "seed": 7, "height": 9, "frequency": 0.035, "octaves": 5, "ridged": True, "base_color": "#4a7a3a", "rock_color": "#6d675e", "high_color": "#f2f4f8", "snow_line": 20, "water_level": -0.2, **k}
TREES = lambda n, avoid=(0, 0, 14): REF("pine", [0, 0, 0], repeat={"count": n, "layout": "scatter", "area": [190, 190], "seed": 4, "scale_jitter": [0.7, 1.5], "rot_jitter_y": True, "on_terrain": True, "avoid": {"center": [avoid[0], avoid[1]], "radius": avoid[2]}})

room = [N("box", [16, 0.3, 12], [0, -0.15, 0], "#8a6040"), N("box", [16, 6, 0.3], [0, 3, -6], "#b08a5e"), N("box", [0.3, 6, 12], [-8, 3, 0], "#a77f55"), N("box", [0.3, 6, 12], [8, 3, 0], "#a77f55"),
        N("box", [3.4, 2.4, 0.15], [-3.5, 3, -5.8], "#bfe4ff", emissive="#ffd9a0", emissive_intensity=0.9), N("box", [3.6, 0.2, 0.2], [-3.5, 4.3, -5.75], DARK), N("box", [3.6, 0.2, 0.2], [-3.5, 1.7, -5.75], DARK),
        N("box", [3, 2.2, 1.2], [5.5, 1.1, -5.2], "#555a60", metal=0.3), N("box", [2.8, 0.1, 1.0], [5.5, 2.25, -5.2], "#222"),
        REF("table", [0, 0, -1.2]), REF("stool", [-1.2, 0, 0.3]), REF("stool", [1.2, 0, 0.3]), REF("stool", [-1.2, 0, -2.6]), REF("stool", [1.2, 0, -2.6]), REF("pancakes", [0, 0.99, -1.2]), REF("lantern", [0, 4.6, -1.2]),
        N("cylinder", [0.3, 0.26, 0.28], [5.0, 2.4, -5.2], "#b0b0b0", metal=0.8, rough=0.3), N("box", [2.2, 0.06, 1.3], [0, 0.01, 2.6], "#8e3a3a")]
SCENES = [
 {"id": "s1", "duration": 5.5, "renderer": "cinematic3d", "style": "dawn aerial", "palette": ["#ffc58a", "#4f6fb0", "#4a7a3a"], "visual_description": "Aerial reveal of a misty mountain range, pine forest, a river and a lone wooden cabin with chimney smoke at dawn.",
  "sky": sky_dawn(), "fog": {"color": "#f3cfae", "near": 60, "far": 330}, "terrain": TERR(flatten=[{"center": [0, 0], "radius": 12, "height": 2}], river={"path": [[-90, -60], [-40, -30], [-10, 25], [30, 60], [60, 110]], "width": 5, "depth": 2}),
  "objects": [REF("cabin", [0, 2, 0], rot=[0, 200, 0]), TREES(380), REF("rock", [0, 0, 0], repeat={"count": 50, "layout": "scatter", "area": [190, 190], "seed": 9, "scale_jitter": [0.8, 3], "rot_jitter_y": True, "on_terrain": True})],
  "effects": [{"type": "smoke", "position": [1.8, 6.3, -1], "area": [0.5, 4, 0.5], "count": 90, "size": 0.9, "wind": [0.5, 0.2]}], "focus": "cabin",
  "camera": shots(shot(0, 5.5, [95, 55, 95], [22, 18, 34], [0, 4, 0], [0, 3, 0], type="aerial", ease="inout", fov=55, fov_to=45)), "transition": {"type": "fade", "duration": 0.5}, "ambience": "wind", "sfx": [{"type": "whoosh", "at": 0.1}]},
 {"id": "s2", "duration": 6, "renderer": "cinematic3d", "style": "warm interior", "palette": ["#3a2415", "#ffb347"], "visual_description": "Warm cabin interior; four friends around a wooden table; Maya cooks.", "background": "#2a1c14", "exposure": 1.15,
  "lights": [{"type": "hemisphere", "color": "#ffe2b8", "ground_color": "#5b3b22", "intensity": 0.9}, {"type": "point", "color": "#ffb36b", "intensity": 3.2, "position": [0, 5, 1], "distance": 30, "cast_shadow": False}, {"type": "directional", "color": "#ffe2c0", "intensity": 1.6, "position": [-6, 9, 8], "target": [0, 1, -1], "cast_shadow": True}],
  "objects": room, "effects": [{"type": "dust", "position": [-3.5, 1, -2], "area": [6, 4, 6], "count": 60, "color": "#ffe9c4", "size": 0.8}, {"type": "smoke", "position": [5.2, 2.4, -5.2], "area": [0.2, 1.5, 0.2], "count": 25, "size": 0.35}],
  "characters": [CH("maya", [4.4, 0, -4], "cook", 180, emotion="happy", holding={"shape": "cylinder", "size": [0.18, 0.15, 0.1], "material": {"color": "#333", "metalness": 0.8}}), CH("jonas", [-1.2, 0, 0.3], "talk", 0, emotion="neutral", position_note=None) if False else CH("jonas", [-1.2, 0, 0.3], "sit", 160, emotion="neutral"),
                 CH("priya", [1.2, 0, 0.3], "sit", 200, emotion="happy"), CH("leo", [0, 0, 1.6], "wave", 180, emotion="happy")],
  "camera": shots(shot(0, 3.2, [-2, 2.6, 8.5], [1, 2.2, 6.6], [0, 1.4, -1], type="medium"), shot(3.2, 6, [0.2, 2.0, -3.6], [1.0, 1.9, -3.9], follow="maya", type="close-up", fov=40)), "focus": "maya",
  "transition": {"type": "wipe", "duration": 0.45}, "ambience": "room", "sfx": [{"type": "sizzle", "at": 0.5}, {"type": "door", "at": 4.0}]},
 {"id": "s3", "duration": 6, "renderer": "cinematic3d", "style": "forest adventure", "palette": ["#9ec5a0", "#2f6b3a"], "visual_description": "The friends hike a trail along a river through a misty pine forest.",
  "sky": {"top": "#6fa0d8", "bottom": "#e3efe6", "sun": {"azimuth": 60, "elevation": 40, "color": "#fff5d6", "intensity": 2.4}, "clouds": {"count": 10, "height": 80, "opacity": 0.7, "area": 400}}, "fog": {"color": "#d6e6dc", "near": 25, "far": 200},
  "terrain": TERR(seed=12, height=6, flatten=[{"center": [0, 8], "radius": 9, "height": 1.2}], river={"path": [[-60, 20], [-20, 14], [20, 20], [60, 12]], "width": 4, "depth": 1.8}, water_level=0),
  "objects": [TREES(320, (0, 4, 6)), REF("rock", [0, 0, 0], repeat={"count": 40, "layout": "scatter", "area": [150, 150], "seed": 5, "scale_jitter": [0.6, 2], "on_terrain": True}), N("box", [7.4, 0.25, 2.2], [0, 0.55, 17], "#6a4528")],
  "effects": [{"type": "leaves", "position": [0, 2, 0], "area": [40, 14, 40], "count": 80, "color": "#c9a23a"}, {"type": "dust", "position": [0, 1, 6], "area": [20, 6, 20], "count": 80, "color": "#ffffff", "size": 0.7}],
  "characters": [CH("maya", [-10, 0, 8], "walk", 90, emotion="happy", path=[[8, 8], [14, 14]], speed=2.0), CH("jonas", [-12.5, 0, 9], "walk", 90, emotion="neutral", path=[[6, 9], [14, 14]], speed=2.0),
                 CH("priya", [-14.8, 0, 7.3], "walk", 90, emotion="happy", path=[[5, 7.3], [14, 13]], speed=2.0), CH("leo", [-9, 0, 9.2], "run", 90, emotion="happy", path=[[11, 9], [15, 14]], speed=3.4)],
  "camera": shots(shot(0, 3, [-4, 2.4, 14], [0, 2.4, 14], look=None, follow="maya", type="tracking", fov=45), shot(3, 6, [6, 1.2, 16], [12, 1.6, 14], follow="jonas", type="low-angle", fov=42, ease="out")), "focus": "maya",
  "transition": {"type": "fade", "duration": 0.4}, "ambience": "forest", "sfx": [{"type": "footsteps", "at": 0.2, "gain": 0.8}]},
 {"id": "s4", "duration": 5.5, "renderer": "cinematic3d", "style": "dramatic storm", "palette": ["#1a2233", "#556"], "visual_description": "A violent storm; friends in raincoats run for shelter, lightning flashes.", "exposure": 0.9,
  "sky": {"top": "#1d2330", "bottom": "#59606e", "clouds": {"count": 30, "height": 50, "color": "#3a3f4c", "opacity": 0.95, "area": 300, "speed": 6}}, "fog": {"color": "#4a5260", "near": 8, "far": 90},
  "terrain": TERR(seed=21, height=5, flatten=[{"center": [0, 0], "radius": 25, "height": 1}], water_level=-3),
  "lights": [{"type": "hemisphere", "color": "#8896b0", "ground_color": "#2a2a30", "intensity": 0.7}, {"type": "directional", "color": "#a9b8dd", "intensity": 1.0, "position": [-20, 40, 20], "cast_shadow": True}],
  "objects": [TREES(260, (0, 0, 8)), REF("cabin", [0, 1, -24], rot=[0, 0, 0], on_terrain=False)],
  "effects": [{"type": "rain", "position": [0, 0, 0], "area": [50, 28, 50], "count": 3500, "color": "#bcd0ee", "speed": 1.1, "wind": [-3, 1]}, {"type": "lightning", "position": [-15, 0, -40], "times": [1.2, 3.6]}, {"type": "leaves", "position": [0, 1, 0], "area": [40, 8, 40], "count": 120, "wind": [-8, 2], "color": "#8a7a3a"}],
  "characters": [CH("maya", [8, 0, 10], "run", 200, variant="storm", emotion="scared", path=[[1, -6], [-1, -20]], speed=3.8), CH("jonas", [11, 0, 12], "run", 200, variant="storm", emotion="scared", path=[[3, -5], [1, -19]], speed=3.6),
                 CH("priya", [5, 0, 12.5], "run", 200, variant="storm", emotion="scared", path=[[-1, -4], [-3, -19]], speed=3.9), CH("leo", [2, 0, 11], "run", 200, variant="storm", emotion="surprised", path=[[-3, -4], [-4, -20]], speed=4.2)],
  "camera": shots(shot(0, 2.8, [-9, 2.2, 4], [-5, 2.0, 0], follow="maya", type="tracking", shake=0.6, fov=50), shot(2.8, 5.5, [10, 3, -2], [6, 2, -10], look=[0, 1.5, -12], look_to=[0, 1.5, -16], type="wide", shake=0.5, fov=55)), "focus": "maya",
  "transition": {"type": "flash", "duration": 0.35}, "ambience": "rain", "sfx": [{"type": "thunder", "at": 1.2}, {"type": "thunder", "at": 3.6}]},
 {"id": "s5", "duration": 5.5, "renderer": "cinematic3d", "style": "night campfire", "palette": ["#0b1230", "#ff8a30"], "visual_description": "Four friends sit around a crackling campfire under a starry sky.", "exposure": 1.2,
  "sky": {"top": "#050a1e", "bottom": "#1c2a52", "moon": True, "stars": 1200}, "fog": {"color": "#101a35", "near": 20, "far": 150},
  "terrain": TERR(seed=7, height=5, flatten=[{"center": [0, 0], "radius": 12, "height": 0.6}], water_level=-4),
  "lights": [{"type": "hemisphere", "color": "#5870b8", "ground_color": "#1a1a22", "intensity": 0.55}, {"type": "directional", "color": "#9cb4ff", "intensity": 0.8, "position": [-30, 40, -20], "cast_shadow": True}],
  "objects": [REF("campfire", [0, 0.6, 0]), TREES(240, (0, 0, 9)), N("cylinder", [0.2, 0.2, 2.2], [3.3, 0.9, 1.2], "#4a2f1a", rot=[0, 0, 90], on_terrain=False), N("cylinder", [0.2, 0.2, 2.2], [-3.3, 0.9, -1.2], "#4a2f1a", rot=[0, 0, 90])],
  "effects": [{"type": "fire", "position": [0, 0.8, 0], "area": [0.7, 1.6, 0.7], "count": 150, "size": 0.55}, {"type": "embers", "position": [0, 1.2, 0], "area": [1, 5, 1], "count": 50, "color": "#ffb060"}, {"type": "fireflies", "position": [0, 0.5, 0], "area": [30, 5, 30], "count": 50}],
  "characters": [CH("maya", [2.2, 0, 1.2], "sit", 250, emotion="happy"), CH("jonas", [-2.2, 0, 1.0], "sit", 110, emotion="happy"), CH("priya", [-1.0, 0, -2.4], "sit", 25, emotion="neutral"), CH("leo", [1.2, 0, -2.2], "talk", 335, emotion="happy")],
  "camera": shots(shot(0, 5.5, [0, 0, 0], look=[0, 1.1, 0], orbit={"center": [0, 0.8, 0], "radius": 11.5, "height": 3.4, "start_deg": 20, "end_deg": 100}, type="orbit", fov=52)), "focus": "campfire",
  "transition": {"type": "dip", "duration": 0.6}, "ambience": "fire", "sfx": [{"type": "crackle", "at": 0.0}]},
 {"id": "s6", "duration": 5.5, "renderer": "cinematic3d", "style": "sunrise finale", "palette": ["#ffb066", "#4f6fb0"], "visual_description": "At sunrise the four friends stand on a ridge, arms raised, looking over a glowing valley.",
  "sky": {"top": "#5b78c0", "bottom": "#ffb27a", "sun": {"azimuth": 180, "elevation": 9, "color": "#ffa050", "intensity": 3.0, "size": 140}, "clouds": {"count": 18, "height": 65, "opacity": 0.85, "color": "#ffd2b0", "area": 450}}, "fog": {"color": "#f4c9a0", "near": 50, "far": 300},
  "terrain": TERR(seed=3, height=14, flatten=[{"center": [0, 0], "radius": 7, "height": 6}], river={"path": [[-60, -90], [-20, -50], [10, -70], [60, -100]], "width": 7, "depth": 3}, water_level=-1.2),
  "objects": [TREES(300, (0, 0, 9)), REF("cabin", [0, 0, 0], position=[-34, 0, -58], on_terrain=True)],
  "effects": [{"type": "dust", "position": [0, 3, -10], "area": [40, 10, 40], "count": 120, "color": "#ffe0b0", "size": 0.9}],
  "characters": [CH("maya", [-2.4, 0, 0], "cheer", 180, emotion="happy"), CH("jonas", [-0.8, 0, 0.4], "point", 170, emotion="happy"), CH("priya", [0.8, 0, 0.3], "wave", 190, emotion="happy"), CH("leo", [2.4, 0, 0], "cheer", 180, emotion="happy")],
  "camera": shots(shot(0, 5.5, [0, 7.6, 15], [0, 14, 38], [0, 7.4, 0], [0, 8, -20], type="dolly-out / crane", fov=42, fov_to=54, ease="inout")), "focus": "maya",
  "transition": {"type": "fade", "duration": 0.6}, "ambience": "wind", "sfx": [{"type": "whoosh", "at": 0.1}]},
]

# --- corrected versions the mock director returns when QC asks for a revision (framing fixes) ---
import copy as _c
_s2 = _c.deepcopy(SCENES[1]); _s2["camera"] = shots(shot(0, 3.2, [0, 2.4, 7.5], [3.0, 2.2, 5.5], [3, 1.3, -3], [3.5, 1.3, -3.2], type="medium", fov=55), shot(3.2, 6, [0.2, 2.0, -3.6], [1.0, 1.9, -3.9], follow="maya", type="close-up", fov=40))
_s4 = _c.deepcopy(SCENES[3]); _s4["camera"] = shots(_s4["camera"]["shots"][0], shot(2.8, 5.5, [14, 3, 4], [10, 3, -8], follow="jonas", type="tracking", shake=0.5, fov=55))
REVISED = {"s2": _s2, "s4": _s4}
_s3 = _c.deepcopy(SCENES[2]); _s3["camera"]["shots"][1] = shot(3, 6, [6, 3, 17], [12, 3, 15], follow="jonas", type="tracking", fov=42, ease="out")
_s6 = _c.deepcopy(SCENES[5]); _s6["camera"] = shots(shot(0, 5.5, [0, 12, 16], [0, 20, 38], [0, 7.4, 0], [0, 8, -20], type="dolly-out / crane", fov=42, fov_to=54, ease="inout"))
REVISED.update({"s3": _s3, "s6": _s6})
