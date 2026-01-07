"""Growth phase definitions and recipes."""

from dataclasses import dataclass
from typing import Dict, Optional
from .entities import TrayState


@dataclass
class PhaseRecipe:
    """Recipe for a growth phase."""
    phase: TrayState
    duration_days: float
    lighting_kwh_per_m2_per_day: float
    hvac_kwh_per_m2_per_day: float
    risk_accumulation_rate: float = 0.0  # per day
    min_duration_days: Optional[float] = None
    max_duration_days: Optional[float] = None
    
    def get_total_energy_per_m2_per_day(self) -> float:
        """Total energy consumption per m² per day."""
        return self.lighting_kwh_per_m2_per_day + self.hvac_kwh_per_m2_per_day


# Baseline phase recipes for saffron
BASELINE_PHASE_RECIPES: Dict[TrayState, PhaseRecipe] = {
    TrayState.DORMANT: PhaseRecipe(
        phase=TrayState.DORMANT,
        duration_days=0.0,  # Variable, depends on scheduling
        lighting_kwh_per_m2_per_day=0.0,  # No lighting
        hvac_kwh_per_m2_per_day=0.1,  # Minimal storage HVAC
        risk_accumulation_rate=0.0,
    ),
    TrayState.ROOTING: PhaseRecipe(
        phase=TrayState.ROOTING,
        duration_days=30.0,
        lighting_kwh_per_m2_per_day=0.0,  # No watering, no lighting
        hvac_kwh_per_m2_per_day=0.2,  # Low energy
        risk_accumulation_rate=0.01,
        min_duration_days=25.0,
        max_duration_days=35.0,
    ),
    TrayState.VEGETATIVE: PhaseRecipe(
        phase=TrayState.VEGETATIVE,
        duration_days=60.0,
        lighting_kwh_per_m2_per_day=2.0,  # Moderate lighting
        hvac_kwh_per_m2_per_day=1.5,  # Moderate HVAC
        risk_accumulation_rate=0.02,
        min_duration_days=55.0,
        max_duration_days=70.0,
    ),
    TrayState.INDUCTION: PhaseRecipe(
        phase=TrayState.INDUCTION,
        duration_days=20.0,
        lighting_kwh_per_m2_per_day=3.0,  # Higher lighting for induction
        hvac_kwh_per_m2_per_day=2.0,  # Higher HVAC
        risk_accumulation_rate=0.03,
        min_duration_days=18.0,
        max_duration_days=25.0,
    ),
    TrayState.FLOWERING: PhaseRecipe(
        phase=TrayState.FLOWERING,
        duration_days=10.0,  # Fixed 10-day window
        lighting_kwh_per_m2_per_day=4.0,  # High lighting
        hvac_kwh_per_m2_per_day=2.5,  # High HVAC
        risk_accumulation_rate=0.05,  # Higher risk during flowering
        min_duration_days=10.0,
        max_duration_days=10.0,  # Fixed window
    ),
    TrayState.HARVEST: PhaseRecipe(
        phase=TrayState.HARVEST,
        duration_days=10.0,  # Overlaps with flowering
        lighting_kwh_per_m2_per_day=4.0,  # Same as flowering
        hvac_kwh_per_m2_per_day=2.5,
        risk_accumulation_rate=0.05,
        min_duration_days=0.0,
        max_duration_days=10.0,
    ),
    TrayState.POST_HARVEST: PhaseRecipe(
        phase=TrayState.POST_HARVEST,
        duration_days=30.0,
        lighting_kwh_per_m2_per_day=1.0,  # Reduced lighting
        hvac_kwh_per_m2_per_day=1.0,  # Reduced HVAC
        risk_accumulation_rate=0.02,
        min_duration_days=25.0,
        max_duration_days=35.0,
    ),
}


def get_phase_recipe(phase: TrayState) -> PhaseRecipe:
    """Get recipe for a phase."""
    return BASELINE_PHASE_RECIPES.get(phase, BASELINE_PHASE_RECIPES[TrayState.DORMANT])


def get_next_phase(current_phase: TrayState) -> Optional[TrayState]:
    """Get next phase in the cycle."""
    phase_sequence = [
        TrayState.DORMANT,
        TrayState.ROOTING,
        TrayState.VEGETATIVE,
        TrayState.INDUCTION,
        TrayState.FLOWERING,
        TrayState.HARVEST,
        TrayState.POST_HARVEST,
    ]
    
    try:
        current_idx = phase_sequence.index(current_phase)
        if current_idx < len(phase_sequence) - 1:
            return phase_sequence[current_idx + 1]
        else:
            # Cycle back to dormant
            return TrayState.DORMANT
    except ValueError:
        return None

