from typing import Dict, List

SFX_CATALOG: Dict[str, str] = {
    "wind": "ambient/mountain_wind.wav",
    "rain": "ambient/storm_rain.wav",
    "thunder": "fx/thunder_crack.wav",
    "fire_crackle": "ambient/campfire.wav",
    "footsteps": "fx/footsteps_dirt.wav",
    "birds": "ambient/forest_birds.wav",
}


def resolve_sfx(cue_names: List[str]) -> List[str]:
    return [SFX_CATALOG[c] for c in cue_names if c in SFX_CATALOG]
