"""Constants shared by prompts and validation. Visual CONTENT is never enumerated here: only the engine's vocabulary (primitive shapes,
effect types, actions...) is, because the Three.js engine can only build what it knows how to build. What gets built from it is up to the model."""
RENDERERS = ["cinematic3d", "infographic", "map", "timeline"]
SHAPES = ["group", "box", "sphere", "cylinder", "cone", "torus", "plane", "capsule", "ring", "lathe", "extrude", "tube", "ref"]
SHAPE_ALIASES = {"cube": "box", "cuboid": "box", "ball": "sphere", "ellipsoid": "sphere", "pyramid": "cone", "disc": "cylinder", "disk": "cylinder", "pipe": "tube", "rope": "tube", "revolve": "lathe", "prism": "extrude", "polygon": "extrude", "quad": "plane", "floor": "plane"}
EFFECTS = ["rain", "snow", "dust", "embers", "fire", "smoke", "fireflies", "leaves", "sparks", "lightning", "bubbles", "confetti"]
LIGHTS = ["directional", "point", "spot", "ambient", "hemisphere"]
TRANSITIONS = ["cut", "fade", "flash", "wipe", "zoom", "dip"]
ACTIONS = ["idle", "stand", "walk", "run", "sit", "jump", "wave", "point", "cook", "fight", "react", "shock", "cheer", "sad", "talk", "carry", "climb", "kneel", "look_around", "sleep", "dance"]
EMOTIONS = ["neutral", "happy", "sad", "angry", "surprised", "scared", "tired"]
HAIR = ["short", "long", "bald", "bun", "ponytail", "curly", "mohawk"]
ACCESSORIES = ["hat", "cap", "glasses", "beard", "scarf", "backpack", "tie"]
OUTFIT_STYLES = ["tshirt", "jacket", "coat", "longsleeve", "robe", "hoodie", "sweater", "raincoat", "dress", "skirt", "vest", "uniform"]
OVERLAY_KINDS = {"infographic": ["counter", "bars", "ranking", "pie", "bars3d"], "map": ["map"], "timeline": ["timeline"]}
AMBIENCE = ["none", "wind", "rain", "fire", "room", "forest", "water", "city", "space"]
SFX = ["footsteps", "thunder", "door", "sizzle", "whoosh", "hit", "crackle", "splash", "click"]
MUSIC = ["calm", "warm", "tense", "epic", "mysterious", "upbeat", "sad"]
EASES = ["linear", "in", "out", "inout"]
CSS_COLORS = set("""aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen""".split())
LIMITS = {"scene_nodes": 700, "repeat_count": 2000, "pos": 2000.0, "size": 1000.0, "effects": 10, "lights": 12, "scenes_min": 4, "scenes_max": 12,
          "scene_dur_min": 2.5, "scene_dur_max": 9.0, "total_max": 90.0, "caption_max": 50, "narration_max": 240}
FPS, WIDTH, HEIGHT = 30, 1080, 1920
