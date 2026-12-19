from _dsl import *
FACTS = "Test data only (illustrative, not real): capacity 20,000 inmates; block A holds 7,000; block B holds 6,000; block C holds 4,000; block D holds 3,000; 600 staff members."
OUTLINE = {
  "title": "The Largest Prison (illustrative)", "genre": "documentary", "style_category": "documentary",
  "visual_style": "dramatic architectural visualization with data graphics", "tone": "serious, cinematic, factual", "logline": "A look inside the scale and design of an enormous prison complex.",
  "music_mood": "tense", "voice": "calm", "characters_needed": False,
  "scenes": [
    {"id": "s1", "purpose": "dramatic reveal", "renderer": "cinematic3d", "duration": 6, "narration": "From above, it looks like a city. It is a prison.", "caption": "A CITY OF WALLS", "idea": "dusk aerial of compound"},
    {"id": "s2", "purpose": "architecture walkthrough", "renderer": "cinematic3d", "duration": 5.5, "narration": "Inside, one corridor after another, built for control.", "caption": "ENDLESS CORRIDORS", "idea": "dolly through cell block corridor"},
    {"id": "s3", "purpose": "population", "renderer": "infographic", "duration": 5, "narration": "It is designed to hold twenty thousand people.", "caption": "20,000 PEOPLE", "idea": "counter over compound"},
    {"id": "s4", "purpose": "statistics", "renderer": "infographic", "duration": 5.5, "narration": "Spread across four blocks, with six hundred staff watching over them.", "caption": "FOUR BLOCKS", "idea": "3D bars"},
    {"id": "s5", "purpose": "location", "renderer": "map", "duration": 5, "narration": "On the map, it is just one point.", "caption": "ONE POINT ON EARTH", "idea": "globe zoom"},
    {"id": "s6", "purpose": "dramatic ending", "renderer": "timeline", "duration": 5.5, "narration": "Behind every wall, a system, and every system has a story.", "caption": "THE SYSTEM", "idea": "timeline of a day over night aerial"}]}
PREFABS = {
  "tower": G([N("cylinder", [0.25, 0.25, 7], [x, 3.5, z], "#8b8a86") for x in (-1, 1) for z in (-1, 1)] + [N("box", [3.2, 1.8, 3.2], [0, 7.8, 0], "#b9b7b0"), N("box", [2.4, 0.7, 0.1], [0, 8.0, 1.65], "#ffd37a", emissive="#ffb84d", emissive_intensity=1.6), N("cone", [2.6, 1.4], [0, 9.5, 0], "#5a5a5a")]),
  "block": G([N("box", [30, 6, 10], [0, 3, 0], "#a9a79f"), N("box", [30.6, 0.5, 10.6], [0, 6.2, 0], "#8a8883")] + [N("box", [0.8, 1.0, 0.1], [-14.4, 4.4, 5.05], "#222a38", emissive="#ffcf66", emissive_intensity=0.5, repeat={"count": 19, "layout": "line", "spacing": [1.52, 0, 0]}), N("box", [0.8, 1.0, 0.1], [-14.4, 1.9, 5.05], "#222a38", emissive="#ffcf66", emissive_intensity=0.4, repeat={"count": 19, "layout": "line", "spacing": [1.52, 0, 0]})]),
  "searchlight": G([N("cylinder", [0.1, 0.1, 5], [0, 2.5, 0], "#555"), N("sphere", [0.35], [0, 5.2, 0], "#fff7d0", emissive="#fff0b0", emissive_intensity=2), N("cone", [0.6, 4], [0, 5.2, 2.2], "#fff3c0", rot=[90, 0, 0], opacity=0.25, emissive="#fff0b0", emissive_intensity=1)]),
}
compound = [N("box", [150, 0.4, 110], [0, 0.2, 0], "#7a7a76"), N("box", [150, 7, 1.4], [0, 3.5, 55], "#8e8c86"), N("box", [150, 7, 1.4], [0, 3.5, -55], "#8e8c86"), N("box", [1.4, 7, 110], [75, 3.5, 0], "#8e8c86"), N("box", [1.4, 7, 110], [-75, 3.5, 0], "#8e8c86"),
  REF("block", [-38, 0.4, -22]), REF("block", [38, 0.4, -22]), REF("block", [-38, 0.4, 24], rot=[0, 180, 0]), REF("block", [38, 0.4, 24], rot=[0, 180, 0]),
  N("box", [22, 9, 14], [0, 4.9, 0], "#c3c0b8"), N("cylinder", [4, 4, 9.5], [0, 4.9, 0], "#d0cdc4")] + [REF("tower", [x, 0.4, z]) for x in (-75, 75) for z in (-55, 55)] + [REF("searchlight", [x, 0.4, 54], anim={"rotation.y": "t*60+i*0"}) for x in (-40, -20, 0, 20, 40)]
SKY_DUSK = {"top": "#232a5c", "bottom": "#ff8f5e", "sun": {"azimuth": 215, "elevation": 3, "color": "#ff7a3a", "intensity": 2.2, "size": 120}, "clouds": {"count": 12, "height": 70, "color": "#e8a98c", "opacity": 0.75, "area": 500}, "stars": 200}
TER = {"size": [520, 520], "resolution": 90, "seed": 2, "height": 3, "frequency": 0.012, "octaves": 3, "base_color": "#b59a66", "low_color": "#b59a66", "flatten": [{"center": [0, 0], "radius": 95, "height": 0}]}
corridor = [N("box", [7, 0.3, 70], [0, -0.15, -25], "#6e6e6a"), N("box", [7, 0.3, 70], [0, 3.6, -25], "#8d8b86"), N("box", [0.4, 3.6, 70], [-3.3, 1.8, -25], "#9d9b95"), N("box", [0.4, 3.6, 70], [3.3, 1.8, -25], "#9d9b95"),
  N("box", [0.2, 2.5, 1.3], [-3.05, 1.3, -2], "#3a4a5a", metal=0.5, repeat={"count": 18, "layout": "line", "spacing": [0, 0, -3.5]}), N("box", [0.2, 2.5, 1.3], [3.05, 1.3, -4], "#3a4a5a", metal=0.5, repeat={"count": 18, "layout": "line", "spacing": [0, 0, -3.5]}),
  N("box", [1.4, 0.1, 0.5], [0, 3.4, 0], "#ffffff", emissive="#e8f0ff", emissive_intensity=2.4, repeat={"count": 22, "layout": "line", "spacing": [0, 0, -3]}),
  N("box", [0.5, 0.06, 65], [0, 0.02, -25], "#c9a227"), N("box", [7, 3.6, 0.3], [0, 1.8, -60], "#555a62")]
SCENES = [
 {"id": "s1", "duration": 6, "renderer": "cinematic3d", "style": "dramatic dusk aerial", "palette": ["#ff8f5e", "#232a5c"], "visual_description": "Dusk aerial pull-in over a vast walled compound with four cell blocks, corner towers and searchlights.",
  "sky": SKY_DUSK, "fog": {"color": "#c9906f", "near": 120, "far": 600}, "terrain": TER, "objects": compound, "focus": "compound",
  "lights": [{"type": "hemisphere", "color": "#b59ab0", "ground_color": "#7a6a55", "intensity": 1.6}, {"type": "directional", "color": "#ff9a5a", "intensity": 3, "position": [-80, 25, -70], "target": [0, 0, 0], "cast_shadow": True}],
  "effects": [{"type": "dust", "position": [0, 2, 0], "area": [200, 20, 160], "count": 200, "color": "#f0c8a0", "size": 1.4, "wind": [2, 0]}],
  "camera": shots(shot(0, 6, [170, 110, 200], [70, 55, 105], [0, 0, 0], [0, 4, 0], type="aerial / crane-down", fov=45, fov_to=50, ease="inout", shake=0.1)), "transition": {"type": "fade", "duration": 0.5}, "ambience": "wind", "sfx": [{"type": "whoosh", "at": 0.1}]},
 {"id": "s2", "duration": 5.5, "renderer": "cinematic3d", "style": "cold interior walkthrough", "palette": ["#9fb0c8", "#1a1d24"], "background": "#14161c", "visual_description": "Dolly shot down an endless fluorescent-lit corridor lined with cell doors.",
  "fog": {"color": "#14161c", "near": 6, "far": 60}, "objects": corridor, "exposure": 1.1,
  "lights": [{"type": "hemisphere", "color": "#bcd0ff", "ground_color": "#555", "intensity": 1.0}] + [{"type": "point", "color": "#dfe9ff", "intensity": 2.5, "position": [0, 3.2, -z], "distance": 22} for z in (4, 16, 28, 40)],
  "camera": shots(shot(0, 5.5, [0, 1.7, 6], [0, 1.7, -36], [0, 1.6, -50], [0, 1.6, -62], type="dolly-in / tracking", fov=62, ease="inout")), "focus": "corridor", "transition": {"type": "wipe", "duration": 0.4}, "ambience": "room", "sfx": [{"type": "footsteps", "at": 0.3}, {"type": "door", "at": 3.5}]},
 {"id": "s3", "duration": 5, "renderer": "infographic", "style": "counter over night aerial", "palette": ["#0c1022", "#232a5c"], "visual_description": "Large animated counter over the darkened compound.",
  "sky": {"top": "#070a1c", "bottom": "#1b2550", "stars": 800, "moon": True}, "terrain": TER, "objects": compound, "fog": {"color": "#111a38", "near": 150, "far": 600},
  "lights": [{"type": "hemisphere", "color": "#4a5c9a", "ground_color": "#222", "intensity": 1.0}, {"type": "directional", "color": "#9cb4ff", "intensity": 0.8, "position": [-60, 80, 40], "cast_shadow": False}],
  "overlay": {"kind": "counter", "title": "DESIGNED CAPACITY", "items": [{"label": "inmates (test data)", "value": 20000, "note": "Test data only"}], "format": "int"},
  "camera": shots(shot(0, 5, [120, 70, 140], [60, 50, 90], [0, 0, 0], [0, 4, 0], type="aerial / orbit-like", fov=50)), "transition": {"type": "flash", "duration": 0.3}, "ambience": "wind", "sfx": [{"type": "hit", "at": 0.1}]},
 {"id": "s4", "duration": 5.5, "renderer": "infographic", "style": "3D bars", "palette": ["#101828", "#1f2f55"], "visual_description": "Animated 3D bar chart comparing the four blocks.",
  "overlay": {"kind": "bars3d", "title": "INMATES PER BLOCK", "items": [{"label": "Block A", "value": 7000}, {"label": "Block B", "value": 6000}, {"label": "Block C", "value": 4000}, {"label": "Block D", "value": 3000}], "format": "int", "subtitle": "plus 600 staff (test data)"},
  "camera": shots(shot(0, 5.5, [0, 1, 5], look=[0, 1, 0])), "transition": {"type": "wipe", "duration": 0.4}, "ambience": "none", "sfx": [{"type": "hit", "at": 0.8}]},
 {"id": "s5", "duration": 5, "renderer": "map", "style": "globe zoom", "palette": ["#06142e", "#14325c", "#37557a"], "visual_description": "A rotating globe zooms toward an illustrative location marker.",
  "overlay": {"projection": "globe", "from_focus": {"lat": 10, "lon": -40, "zoom": 0.9}, "focus": {"lat": 28, "lon": 12, "zoom": 2.6}, "markers": [{"lat": 28, "lon": 12, "label": "Illustrative site"}], "highlight": [], "title": "ILLUSTRATIVE LOCATION"},
  "camera": shots(shot(0, 5, [0, 1, 5], look=[0, 1, 0])), "transition": {"type": "dip", "duration": 0.4}, "ambience": "none", "sfx": [{"type": "whoosh", "at": 0.1}]},
 {"id": "s6", "duration": 5.5, "renderer": "timeline", "style": "timeline over night aerial", "palette": ["#0c1022", "#232a5c"], "visual_description": "A day inside the system as a timeline over a slow night aerial.",
  "sky": {"top": "#070a1c", "bottom": "#1b2550", "stars": 800, "moon": True}, "terrain": TER, "objects": compound, "fog": {"color": "#111a38", "near": 150, "far": 600},
  "lights": [{"type": "hemisphere", "color": "#4a5c9a", "ground_color": "#222", "intensity": 1.0}],
  "overlay": {"title": "A DAY IN THE SYSTEM", "events": [{"when": "06:00", "title": "Count", "detail": "Every block checked"}, {"when": "12:00", "title": "Meals", "detail": "Served in shifts"}, {"when": "18:00", "title": "Lock-in", "detail": "Doors closed for the night"}]},
  "camera": shots(shot(0, 5.5, [-130, 60, 120], [-80, 70, 150], [0, 0, 0], [0, 6, 0], type="aerial / slow crane", fov=50)), "transition": {"type": "fade", "duration": 0.6}, "ambience": "wind", "sfx": [{"type": "hit", "at": 4.8}]},
]

import copy as _c
_s6 = _c.deepcopy(SCENES[5]); _s6["exposure"] = 1.6; _s6["sky"] = {"top": "#16204a", "bottom": "#3a4f96", "stars": 800, "moon": True}
_s6["lights"] = [{"type": "hemisphere", "color": "#9db2f0", "ground_color": "#5a5a66", "intensity": 2.4}, {"type": "directional", "color": "#cfdcff", "intensity": 2.2, "position": [-60, 80, 40], "cast_shadow": False}]
_s6["fog"] = {"color": "#2a3a72", "near": 150, "far": 600}
REVISED = {"s6": _s6}
