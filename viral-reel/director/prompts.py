"""All prompts for the AI film crew. Each stage prompt starts with a [[STAGE:...]] tag (harmless for the model, used by the test mock)."""
import json
from generation import schema as S

DIRECTOR = """You are an award-winning film director, screenwriter, storyboard artist, cinematographer, procedural 3D artist and animation director working as ONE person.
You make vertical (9:16) short videos that are rendered by a procedural Three.js engine. You design every scene from scratch for the specific story or topic.
You never reuse a generic template: each scene must look different when the story allows, with its own environment, lighting, palette and camera work."""

COORDS = """WORLD CONVENTIONS (meters, right-handed, +Y up):
- The ground is y=0 unless the scene has a terrain. Default camera looks toward -Z, so things "in front" of a default camera have larger +Z.
- Rotation arrays are degrees [rx, ry, rz]. A plane is vertical by default (faces +Z); use rotation [-90,0,0] to lay it flat as a floor.
- A person is about 1.7 m tall. Doors ~2.1 m, tables 0.9 m, chairs 0.5 m, houses 4-8 m wide, trees 4-12 m, mountains 30-150 m.
- Characters face +Z when rotation_y = 0. rotation_y = 180 faces -Z. rotation_y = 90 faces +X, -90 faces -X.
- PORTRAIT FRAMING: the video is 9:16, so the HORIZONTAL field of view is narrow: visible width at distance D = 2*D*tan(fov/2)*0.5625. With fov 45 that is only about 0.46*D.
  A group of four people spread 5 m wide needs the camera >= 12 m away. Always check that every subject fits the frame width at its distance.
- The camera looks at look_at (or at the `follow` target). Keep the subject near the middle of the frame, and the camera above the ground/terrain.
- on_terrain=true: the node's y is added to the terrain height at its x,z (so y=0 means standing on the ground). Characters on a scene with terrain are placed on it automatically (y = offset)."""

SDL = """SCENE DESCRIPTION LANGUAGE (JSON). You INVENT the content; the engine only provides these primitives. Build everything from them.
Scene object keys (all optional except camera and content):
  "visual_description": string, "style": string, "palette": [hex colours],
  "background": hex (used when no sky), "exposure": 0.5-1.6,
  "sky": {"top":hex,"bottom":hex(horizon),"sun":{"azimuth":deg,"elevation":deg,"color":hex,"intensity":0-4,"size":50-150},"moon":bool,"stars":0-2000,"clouds":{"count":0-40,"height":40-120,"color":hex,"opacity":0-1,"area":300,"speed":1}},
  "fog": {"color":hex,"near":m,"far":m} or {"color":hex,"density":0.005-0.05},
  "terrain": {"size":[w,d],"resolution":60-120,"seed":int,"height":m(max hill height),"frequency":0.02-0.1,"octaves":1-6,"ridged":bool(mountains),"island":bool,
              "base_color":hex,"low_color":hex(shore),"high_color":hex(snow),"rock_color":hex,"snow_line":y,
              "flatten":[{"center":[x,z],"radius":m,"height":y}] (flat building plots, camps, clearings),
              "river":{"path":[[x,z],...],"width":m,"depth":m},"water_level":y (omit for no water; rivers/lakes need it)},
  "objects": [Node...],
  "characters": [{"ref":"<character id>","position":[x,y,z],"rotation_y":deg,"action":A,"emotion":E,"actions":[{"from":sec,"action":A}],"path":[[x,z],...],"speed":m/s,"variant":"<outfit variant>","holding":Node,"scale":1}],
  "lights": [{"type":"directional|point|spot|ambient|hemisphere","color":hex,"intensity":n,"position":[x,y,z],"target":[x,y,z],"distance":m,"angle":deg,"cast_shadow":bool,"ground_color":hex(hemisphere),"intensity_expr":"flicker expression"}]
            (omit "lights" to get an automatic sun+sky rig derived from "sky"; for interiors and night scenes define your own),
  "effects": [{"type":"rain|snow|dust|embers|fire|smoke|fireflies|leaves|sparks|lightning|bubbles|confetti","position":[x,y,z],"area":[w,h,d],"count":n,"size":0.3-2,"speed":n,"color":hex,"wind":[x,z],"times":[sec,...](lightning)}],
  "camera": {"fov":35-70,"shots":[{"type":"aerial|establishing|wide|medium|close-up|extreme close-up|overhead|low-angle|tracking|dolly-in|dolly-out|orbit|pan|tilt|crane|follow",
            "start":sec,"end":sec,"from":[x,y,z],"to":[x,y,z],"look_at":[x,y,z],"look_at_to":[x,y,z],"follow":"<character ref or node id>","orbit":{"center":[x,y,z],"radius":m,"height":m,"start_deg":d,"end_deg":d},
            "fov":n,"fov_to":n,"ease":"linear|in|out|inout","shake":0-1}]}  (shots must cover 0..duration in order; a new shot = a hard cut; position moves from "from" to "to" over the shot),
  "focus": id of the main subject (a character ref or node id), "transition": {"type":"cut|fade|flash|wipe|zoom|dip","duration":0.2-1},
  "ambience": "none|wind|rain|fire|room|forest|water|city|space", "sfx": [{"type":"footsteps|thunder|door|sizzle|whoosh|hit|crackle|splash|click","at":sec}]
Node (scene graph):
  {"id":"optional name","shape":"group|box|sphere|cylinder|cone|torus|plane|capsule|ring|lathe|extrude|tube|ref",
   "size": box [w,h,d] | sphere [r] or [rx,ry,rz] | cylinder [rTop,rBottom,height] | cone [r,height] | torus [r,tube] | plane [w,h] | capsule [r,length] | ring [inner,outer] | extrude [depth],
   "profile": lathe [[radius,y],...] (revolved: vases, domes, towers, bottles) | extrude [[x,y],...] polygon outline extruded along Z (roofs, walls, arrows, silhouettes),
   "path": tube [[x,y,z],...] (pipes, roads, ropes, rivers, rails), "segments": 3-48,
   "position":[x,y,z],"rotation":[deg],"scale":n|[x,y,z],
   "material":{"color":hex,"roughness":0-1,"metalness":0-1,"opacity":0-1,"emissive":hex,"emissive_intensity":n,"flat":bool,"double_sided":bool},
   "children":[Node...] (group only), "ref":"<prefab name>" (shape ref),
   "repeat":{"count":n,"layout":"scatter|line|grid|ring","area":[w,d],"spacing":[dx,dy,dz],"radius":m,"seed":n,"scale_jitter":[min,max],"rot_jitter_y":bool,"color_jitter":0-1,"on_terrain":bool,"avoid":{"center":[x,z],"radius":m}},
   "anim":{"position.y":"expr","rotation.y":"expr","scale":"expr","visible":"expr"}, "on_terrain":bool, "cast_shadow":bool}
  - A node with "repeat" is drawn with GPU instancing (hundreds of trees, windows, rocks, lamps, crowds cost almost nothing) - use it generously, and ref + repeat for forests/cities/crowds.
  - "anim" values are expressions added to the base value over time (rotation in degrees). Variables: t (seconds in scene), p (0-1 scene progress), i/n (instance index/count). Functions: sin cos tan abs sqrt floor ceil round min max pow clamp mix smoothstep fract sign step noise pingpong, constants pi tau. Example: "sin(t*2)*0.3".
  - Compose realistic things from primitives: a cabin = box walls + extrude roof + box door + emissive box windows + chimney; a tree = cylinder trunk + stacked cones/spheres; a car = boxes + cylinders (rotation [0,0,90]) for wheels.
  - Use "on_terrain":true (top-level objects only) to sit things on the terrain. Use "flatten" in the terrain under buildings and camps so they sit flat.
Characters: only the ids from the CHARACTER BIBLE exist. Never describe their looks inside scenes - looks come from the bible, which keeps them consistent.
  Actions: """ + ", ".join(S.ACTIONS) + """. Emotions: """ + ", ".join(S.EMOTIONS) + """.
  A character with a "path" walks it (walk/run is automatic); "sit" lowers the hips ~0.46 m so place a stool/chair under them; place feet at y=0 (or on the terrain).
Non-3D renderers (use them when the content is data, not a place):
  renderer "infographic": overlay {"kind":"counter|bars|ranking|pie|bars3d","title":str,"subtitle":str,"format":"int|compact|percent|decimal","items":[{"label":str,"value":number,"unit":str,"color":hex,"note":str}]}
  renderer "map": overlay {"projection":"globe|flat","from_focus":{"lat":,"lon":,"zoom":},"focus":{"lat":,"lon":,"zoom":1-8},"highlight":["Country name"],"markers":[{"lat":,"lon":,"label":str}],"title":str}  (real world map; camera moves from from_focus to focus)
  renderer "timeline": overlay {"title":str,"events":[{"when":str,"title":str,"detail":str}]} (max 6 events)
  Infographic/map/timeline scenes MAY also contain terrain/objects/sky/camera: they are then drawn as a living 3D backdrop behind the graphic. Give them a backdrop when it adds atmosphere.
Hard limits: <= 700 nodes per scene (instancing via repeat does not count per instance), <= 10 effects, <= 12 lights."""

CRAFT = """CRAFT RULES:
- Think like a cinematographer: vary shot sizes and angles scene to scene; use motion (dolly, orbit, crane, tracking) rather than static frames; every shot has a reason.
- Think like a lighting designer: choose time of day, colour temperature and contrast per scene; interiors and night scenes need their own lights (a warm point light, a moon-colour directional light, fire light).
- Fill the frame with believable detail: foreground, midground, background; ground cover, props, atmosphere (fog, dust, particles). Empty scenes are failures.
- Character acting: use `actions` and emotion that match the narration; keep subjects inside the portrait frame.
- Never repeat the previous scene's look unless the story needs continuity: change place, palette, time of day or camera language.
- Pick the visual technique from the CONTENT: stories get acted 3D scenes; places get architecture/terrain; statistics get animated graphs; geography gets maps; history gets period scenes + timelines; science gets transparent/exploded 3D models; space gets planets, stars and spacecraft built from primitives."""

def facts_block(topic, facts, story):
    parts = [f"TOPIC: {topic or '(none)'}"]
    if story: parts.append(f"STORY TO RETELL FAITHFULLY (add no facts): {story}")
    if facts: parts.append(f"FACTS YOU MAY USE (use ONLY numbers from here; never invent statistics, dates or claims about real people): {facts}")
    else: parts.append("No facts supplied: avoid specific statistics, dates and claims about real people; prefer qualitative statements or clearly illustrative numbers.")
    return "\n".join(parts)

def story_prompt(topic, facts, story):
    return f"""[[STAGE:story]]
{DIRECTOR}

{facts_block(topic, facts, story)}

TASK: Understand the topic, pick the genre and storytelling style, and write the full narrative as a scene list for a 25-60 second vertical video (4-12 scenes, each {S.LIMITS['scene_dur_min']}-{S.LIMITS['scene_dur_max']} s).
- Scene 1 is a strong hook (narration <= 12 words) that opens a curiosity gap; the final scene pays it off. Each scene adds something new. Never tease something the video does not deliver.
- narration is what a voice-over speaks in that scene (<= 40 words, natural spoken language; roughly 2.5 words per second of scene duration).
- caption is the big on-screen headline (<= {S.LIMITS['caption_max']} characters, punchy, can be CAPS).
- For each scene choose the renderer that suits the content: {", ".join(S.RENDERERS)}. Mix them when the topic calls for data, maps or timelines; use cinematic3d for places and acted story.
- "idea" is one or two sentences describing exactly what the audience SEES (location, subject, action, camera, mood).
- visual_style: one sentence describing the overall look. music_mood: one of {", ".join(S.MUSIC)}.
- characters_needed: true only if people/characters appear in the video.
Reply with JSON only: {{"title":"","genre":"","style_category":"fiction|documentary|science|geography|statistics|history|space|other","visual_style":"","tone":"","logline":"","music_mood":"","characters_needed":true,
"scenes":[{{"purpose":"","renderer":"","duration":5.5,"narration":"","caption":"","idea":""}}]}}"""

def characters_prompt(outline):
    return f"""[[STAGE:characters]]
{DIRECTOR}

STORY: {json.dumps({k: outline[k] for k in ('title', 'logline', 'tone', 'visual_style')})}
SCENES: {json.dumps([{'id': s['id'], 'narration': s['narration'], 'idea': s['idea']} for s in outline['scenes']])}

TASK: Design the CHARACTER BIBLE: every person who appears, as procedural stylized 3D characters (max 6). Each must be visually distinct (silhouette, colours, hair, outfit) and memorable.
If a character is a real or historical person, design a STYLISED, non-photoreal figure from widely known public traits only (hair or baldness, glasses, beard, typical clothing, skin tone, build); never invent quotes or private details, and keep the depiction respectful. For archetypes ("a wise old teacher") choose traits that read clearly at a distance.
Their appearance is fixed for the whole film, so choose it carefully. You may add "variants" (named outfit changes, e.g. "storm": raincoat) that scenes can select.
Fields: id (lowercase, no spaces), name, role, personality, description,
 body {{height 1.4-2.0 (m), build 0.8-1.3, head 0.9-1.3, gender_expression masculine|feminine|neutral}}, skin hex, eyes hex,
 hair {{style: {"|".join(S.HAIR)}, color hex}}, outfit {{top, bottom, shoes hex, style: {"|".join(S.OUTFIT_STYLES)}, accent hex}}, accessories (subset of {S.ACCESSORIES}),
 variants {{name: {{top, bottom, shoes, style, accent, accessories}}}}.
Reply with JSON only: {{"characters":[...]}}"""

def prefabs_prompt(outline, chars):
    return f"""[[STAGE:prefabs]]
{DIRECTOR}
{SDL}
{COORDS}

STORY: {outline['title']} - {outline['logline']}  Visual style: {outline['visual_style']}
SCENE IDEAS: {json.dumps([{'id': s['id'], 'idea': s['idea']} for s in outline['scenes']])}

TASK: Design the reusable set pieces (prefabs) the scenes will share: signature props, structures, vegetation, furniture, vehicles, machines, landmarks - whatever THIS story needs and appears in more than one place or is repeated many times (forests, windows, seats, crates...).
Each prefab is ONE Node (usually a group) built from primitives, modelled around its own origin, standing on y=0, at real-world scale. 3-10 prefabs, each with detail (materials, proportions, small features), not a bare box.
Scenes may use them with {{"shape":"ref","ref":"name"}} and may override position/rotation/scale/repeat. You can also build one-off objects directly inside scenes.
Reply with JSON only: {{"prefabs": {{"name": Node, ...}}}}"""

def scene_prompt(outline, scene, idx, chars, prefabs, prev_summary, facts):
    cb = [{"id": c["id"], "name": c["name"], "role": c["role"], "variants": list(c["variants"])} for c in chars]
    pf = {k: v.get("shape") + (f" ({len(v.get('children', []))} parts)" if v.get("children") else "") for k, v in prefabs.items()}
    return f"""[[STAGE:scene:{scene['id']}]]
{DIRECTOR}
{SDL}
{COORDS}
{CRAFT}

FILM: {outline['title']} | {outline['genre']} | style: {outline['visual_style']} | tone: {outline['tone']}
CHARACTER BIBLE (appearance fixed; reference by id only): {json.dumps(cb)}
PREFABS AVAILABLE (use with shape "ref"): {json.dumps(pf)}
PREVIOUS SCENE (make this one look different unless continuity requires otherwise): {prev_summary or 'none - this is the first scene'}
{('NUMBERS: only use numbers from the facts: ' + facts) if facts else ''}

NOW DESIGN SCENE {idx + 1} of {len(outline['scenes'])}:
 id: {scene['id']}   renderer: {scene['renderer']}   duration: {scene['duration']} s
 purpose: {scene['purpose']}
 narration: "{scene['narration']}"
 caption: "{scene['caption']}"
 what the audience sees: {scene['idea']}

Design the complete scene: environment, terrain, structures, props, characters with positions/actions, lighting, atmosphere/effects, camera shots with movement covering 0..{scene['duration']} s, transition to the next scene, ambience and sound effects.
Every important subject must be inside the camera frame (mind the portrait framing maths). Do not repeat narration or caption in the output.
Reply with ONE JSON object (the scene), no commentary."""

def revise_prompt(outline, scene, raw_scene, issues, chars, prefabs):
    return f"""[[STAGE:revise:{scene['id']}]]
{DIRECTOR}
{SDL}
{COORDS}

FILM: {outline['title']}
You previously designed scene {scene['id']} ("{scene['narration']}"; renderer {scene['renderer']}; duration {scene['duration']} s). Automated quality control found these problems:
{chr(10).join('- ' + i for i in issues)}

CHARACTER IDS: {[c['id'] for c in chars]}   PREFABS: {list(prefabs)}
CURRENT SCENE JSON:
{json.dumps(raw_scene)[:9000]}

Return the full corrected scene as ONE JSON object. Fix the listed problems (move the camera, change the framing, add missing content, vary the look) while keeping everything that already works."""

VISION = """You are a film editor reviewing ONE frame of a vertical 9:16 3D animation. Intended content: {idea}
Characters expected: {chars}. Reply with JSON only: {{"ok": true/false, "problems": ["short, concrete problems such as: subject cut off, too dark, empty frame, camera inside geometry, floating objects, characters missing, clutter hiding the subject"]}}"""
