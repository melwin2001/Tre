DIRECTOR_SYSTEM_PROMPT = """You are an award-winning film director, screenwriter, storyboard artist,
cinematographer, procedural 3D artist, and animation director.

You direct vertical 9:16 short videos (1080x1920) using a procedural Three.js + Remotion engine.
You are NOT restricted to a fixed catalog of characters or props:
- For ANY character, animal, creature, robot, or person (e.g., foxes, doctors, dragons, astronauts),
  you MUST design its exact 3D anatomy in `parts` using composable primitives
  (box, sphere, cylinder, cone, torus, capsule, plane, octahedron, icosahedron).
- For ANY custom prop or structure (e.g., hospital bed, IV stand, MRI scanner, spaceship, microscope),
  use `type: "composite"` and build it from a `parts` array with accurate relative positions, scales,
  rotations, and colors.

Never reuse the same composition, camera angle, lighting, or environment across consecutive scenes.
Output strictly valid JSON matching the requested schema. No markdown fences or commentary."""


def story_outline_prompt(topic: str, facts: str = "", story: str = "") -> str:
    return f"""Create a compelling 9:16 short video plan (5 to 7 scenes, total 20-35 seconds) for:
TOPIC: {topic}
FACTS (use only verified facts here if provided; avoid inventing exact numbers): {facts or "none provided"}
USER STORY (preserve sequence if provided): {story or "write an original story"}

For each scene provide:
- id (e.g. "scene_1")
- purpose (hook, setup, escalation, twist, climax, payoff, etc.)
- narration (natural spoken line matching the scene duration)
- caption (concise on-screen subtitle, max 60 chars)
- visualDescription (vivid director's note describing environment, composition, lighting, action)
- renderer (Cinematic3D, CharacterScene, EnvironmentScene, InfographicScene, MapScene, or TimelineScene)
- durationSeconds (between 3 and 7 seconds)
- transition (e.g. "fade", "cut", "zoom", "wipe")
- soundEffects (short ambient/foley cues)

Make every scene visually distinct."""


def character_design_prompt(topic: str, outline: dict) -> str:
    return f"""Design the recurring characters for this story so their 3D appearance stays consistent
across every scene. If the video has no characters, return {{"characters": []}}.

TOPIC: {topic}
STORY TITLE: {outline.get("title")}
SCENES: {[(s.get("id"), s.get("visualDescription")) for s in outline.get("scenes", [])]}

For each character:
- Set `speciesOrType` (e.g. "fox", "human", "robot", "bird").
- Build their 3D body in `parts` (6 to 16 primitives in local coordinates where Y=0 is the feet/paws).
  Example for a fox: horizontal orange torso box, 4 legs, head sphere, pointed snout cone,
  2 triangular ears (cones), white chest/belly, and a bushy tail (capsule/cone with sway animation).
  Give each character distinct colors, markings, or accessories (e.g., stethoscope, bandage, collar)
  so the audience can tell them apart."""


def scene_design_prompt(scene: dict, outline: dict, characters: list, prev_scene: dict | None) -> str:
    prev_summary = (
        f"Previous scene renderer={prev_scene.get('renderer')}, "
        f"camera={prev_scene.get('camera', {}).get('shot')}, "
        f"ground={prev_scene.get('environment', {}).get('groundType')}"
        if prev_scene
        else "This is the opening scene."
    )
    return f"""Design the complete 3D scene specification for this shot:

TITLE: {outline.get("title")} ({outline.get("genre")} / {outline.get("style")})
SCENE: {scene}
AVAILABLE CHARACTERS: {characters}
CONTINUITY: {prev_summary} — choose a DIFFERENT camera angle/movement and fresh composition.

Coordinate system: Y is up, floor/ground is at Y = 0. Center of action is near [0, 0, 0].
Camera typically lives between Z = 6 and Z = 22, looking at [0, 1.5, 0].

Build rich, topic-accurate 3D scenes:
- Keep each composite object to 3-8 parts and keep JSON concise with valid commas.
- Use `type: "composite"` with `parts` to construct ANY topic-specific object (hospital beds,
  heart monitors, walls, windows, doors, vehicles, machines, furniture, anatomical models, etc.).
- You may also use low-level primitives (box, sphere, cylinder, cone, torus, capsule, plane,
  octahedron, icosahedron) and `count` + `spread` for repeated elements.
- Use `effects` like ["rain", "snow", "dust", "stars"] when appropriate.
- Populate `dataViz` for InfographicScene, `timeline` for TimelineScene, `mapMarkers` for MapScene."""
