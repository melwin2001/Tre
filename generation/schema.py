"""Open-ended JSON schemas for AI-directed 3D video generation.

Allows GPT-OSS 20B to invent ANY object, prop, animal, creature, or character
dynamically from composable 3D primitives (`parts`), without relying on a fixed catalog.
"""

VEC3_SCHEMA = {
    "type": "array",
    "items": {"type": "number"},
    "minItems": 3,
    "maxItems": 3,
}

MATERIAL_SCHEMA = {
    "type": "object",
    "properties": {
        "roughness": {"type": "number"},
        "metalness": {"type": "number"},
        "emissive": {"type": "string"},
        "emissiveIntensity": {"type": "number"},
        "opacity": {"type": "number"},
        "transparent": {"type": "boolean"},
        "wireframe": {"type": "boolean"},
    },
}

ANIMATION_SCHEMA = {
    "type": "object",
    "properties": {
        "kind": {"type": "string"},
        "speed": {"type": "number"},
        "amplitude": {"type": "number"},
    },
}

PART_SCHEMA = {
    "type": "object",
    "required": ["shape", "position"],
    "properties": {
        "name": {"type": "string"},
        "shape": {
            "type": "string",
            "enum": ["box", "sphere", "cylinder", "cone", "torus", "capsule", "plane", "octahedron", "icosahedron"],
        },
        "position": VEC3_SCHEMA,
        "rotation": VEC3_SCHEMA,
        "scale": VEC3_SCHEMA,
        "color": {"type": "string"},
        "material": MATERIAL_SCHEMA,
        "animation": ANIMATION_SCHEMA,
    },
}

STORY_OUTLINE_SCHEMA = {
    "type": "object",
    "required": ["title", "genre", "style", "hook", "scenes"],
    "properties": {
        "title": {"type": "string"},
        "genre": {"type": "string"},
        "style": {"type": "string"},
        "hook": {"type": "string"},
        "colorPalette": {"type": "array", "items": {"type": "string"}},
        "scenes": {
            "type": "array",
            "minItems": 4,
            "maxItems": 10,
            "items": {
                "type": "object",
                "required": ["id", "purpose", "narration", "visualDescription", "renderer", "durationSeconds"],
                "properties": {
                    "id": {"type": "string"},
                    "purpose": {"type": "string"},
                    "narration": {"type": "string"},
                    "caption": {"type": "string"},
                    "visualDescription": {"type": "string"},
                    "renderer": {
                        "type": "string",
                        "enum": [
                            "Cinematic3D",
                            "CharacterScene",
                            "EnvironmentScene",
                            "InfographicScene",
                            "MapScene",
                            "TimelineScene",
                        ],
                    },
                    "durationSeconds": {"type": "number", "minimum": 2.0, "maximum": 12.0},
                    "transition": {"type": "string"},
                    "soundEffects": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
    },
}

CHARACTER_SHEET_SCHEMA = {
    "type": "object",
    "required": ["characters"],
    "properties": {
        "characters": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "name", "speciesOrType", "appearance", "palette", "proportions", "parts"],
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "speciesOrType": {"type": "string"},
                    "appearance": {"type": "string"},
                    "hairColor": {"type": "string"},
                    "skinTone": {"type": "string"},
                    "clothing": {"type": "string"},
                    "palette": {
                        "type": "object",
                        "properties": {
                            "primary": {"type": "string"},
                            "secondary": {"type": "string"},
                            "accent": {"type": "string"},
                        },
                    },
                    "proportions": {
                        "type": "object",
                        "properties": {
                            "height": {"type": "number"},
                            "build": {"type": "number"},
                        },
                    },
                    "personality": {"type": "string"},
                    "abilities": {"type": "array", "items": {"type": "string"}},
                    "parts": {"type": "array", "items": PART_SCHEMA},
                },
            },
        }
    },
}

OBJECT_SCHEMA = {
    "type": "object",
    "required": ["type", "position"],
    "properties": {
        "name": {"type": "string"},
        "type": {
            "type": "string",
            "enum": [
                "composite",
                "box",
                "sphere",
                "cylinder",
                "cone",
                "torus",
                "capsule",
                "plane",
                "octahedron",
                "icosahedron",
                "tree",
                "mountain",
                "building",
                "cabin",
                "campfire",
                "water",
                "rock",
                "cloud",
                "lantern",
                "table",
                "chair",
                "bridge",
            ],
        },
        "position": VEC3_SCHEMA,
        "rotation": VEC3_SCHEMA,
        "scale": VEC3_SCHEMA,
        "color": {"type": "string"},
        "material": MATERIAL_SCHEMA,
        "animation": ANIMATION_SCHEMA,
        "parts": {"type": "array", "items": PART_SCHEMA},
        "count": {"type": "integer", "minimum": 1, "maximum": 200},
        "spread": VEC3_SCHEMA,
    },
}

SCENE_DESIGN_SCHEMA = {
    "type": "object",
    "required": ["id", "environment", "lighting", "camera", "objects"],
    "properties": {
        "id": {"type": "string"},
        "visualStyle": {"type": "string"},
        "environment": {
            "type": "object",
            "properties": {
                "skyTop": {"type": "string"},
                "skyBottom": {"type": "string"},
                "groundColor": {"type": "string"},
                "groundType": {"type": "string"},
                "terrainHeight": {"type": "number"},
                "fogColor": {"type": "string"},
                "fogNear": {"type": "number"},
                "fogFar": {"type": "number"},
                "effects": {"type": "array", "items": {"type": "string"}},
            },
        },
        "lighting": {
            "type": "object",
            "properties": {
                "preset": {"type": "string"},
                "ambientColor": {"type": "string"},
                "ambientIntensity": {"type": "number"},
                "sunColor": {"type": "string"},
                "sunIntensity": {"type": "number"},
                "sunPosition": VEC3_SCHEMA,
                "accentColor": {"type": "string"},
                "accentPosition": VEC3_SCHEMA,
                "accentIntensity": {"type": "number"},
            },
        },
        "camera": {
            "type": "object",
            "properties": {
                "shot": {"type": "string"},
                "movement": {"type": "string"},
                "startPosition": VEC3_SCHEMA,
                "endPosition": VEC3_SCHEMA,
                "lookAt": VEC3_SCHEMA,
                "fov": {"type": "number"},
            },
        },
        "objects": {"type": "array", "items": OBJECT_SCHEMA},
        "characters": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "position", "action"],
                "properties": {
                    "id": {"type": "string"},
                    "position": VEC3_SCHEMA,
                    "rotationY": {"type": "number"},
                    "action": {"type": "string"},
                    "emotion": {"type": "string"},
                    "targetPosition": VEC3_SCHEMA,
                },
            },
        },
        "dataViz": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "unit": {"type": "string"},
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "label": {"type": "string"},
                            "value": {"type": "number"},
                            "color": {"type": "string"},
                        },
                    },
                },
            },
        },
        "timeline": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "year": {"type": "string"},
                    "label": {"type": "string"},
                    "description": {"type": "string"},
                },
            },
        },
        "mapMarkers": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "label": {"type": "string"},
                    "x": {"type": "number"},
                    "z": {"type": "number"},
                    "highlight": {"type": "boolean"},
                },
            },
        },
    },
}
