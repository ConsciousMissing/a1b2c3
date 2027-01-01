from dataclasses import dataclass
from typing import Dict

@dataclass
class AvatarVisualProfile:
    primary_hex: str
    secondary_hex: str
    rotation_speed: float
    aura_pulse: float
    intent_label: str

def compute_4d_profile(
    arousal: float,
    estop_active: bool,
    twin_safe: bool,
    winner_source: str,
    env_color_hex: str = "#00bfa5",
) -> Dict[str, object]:
    if estop_active or not twin_safe:
        prof = AvatarVisualProfile(
            primary_hex="#ff2a55",
            secondary_hex="#ff7b00",
            rotation_speed=0.002,
            aura_pulse=0.10,
            intent_label="REFLEX_HOLD_ESTOP",
        )
    elif arousal > 0.45:
        prof = AvatarVisualProfile(
            primary_hex="#ffd700",
            secondary_hex=env_color_hex or "#d4af37",
            rotation_speed=0.012 + arousal * 0.045,
            aura_pulse=0.35 + arousal * 0.4,
            intent_label=f"ACTIVE_{winner_source.upper()}",
        )
    else:
        prof = AvatarVisualProfile(
            primary_hex="#00e5ff",
            secondary_hex=env_color_hex or "#00bfa5",
            rotation_speed=0.008 + arousal * 0.02,
            aura_pulse=0.18 + arousal * 0.2,
            intent_label="HOMEOSTATIC_4D_DRIFT" if winner_source == "quiet" else f"ATTEND_{winner_source.upper()}",
        )
    return {
        "primary_hex": prof.primary_hex,
        "secondary_hex": prof.secondary_hex,
        "rotation_speed": round(prof.rotation_speed, 4),
        "aura_pulse": round(prof.aura_pulse, 3),
        "intent_label": prof.intent_label,
    }
