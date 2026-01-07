"""Core entities: Tray, Robot, Dryer, Sensor, CormInventory."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, List
from enum import Enum


class TrayState(Enum):
    """Growth phases for trays."""
    DORMANT = "dormant"
    ROOTING = "rooting"
    VEGETATIVE = "vegetative"
    INDUCTION = "induction"
    FLOWERING = "flowering"
    HARVEST = "harvest"
    POST_HARVEST = "post_harvest"


class RobotStatus(Enum):
    """Robot operational status."""
    IDLE = "idle"
    WORKING = "working"
    MAINTENANCE = "maintenance"
    CHARGING = "charging"


class RobotType(Enum):
    """Robot types."""
    HARVEST = "harvest"
    LOGISTICS = "logistics"
    MULTI = "multi"


class DryerStatus(Enum):
    """Dryer operational status."""
    IDLE = "idle"
    DRYING = "drying"
    COOLING = "cooling"
    MAINTENANCE = "maintenance"


@dataclass
class Tray:
    """Represents a cultivation tray."""
    id: str
    area_m2: float = 0.72
    corm_count: int = 450  # 625 corms/m² × 0.72 m²
    state: TrayState = TrayState.DORMANT
    location: str = "storage"
    created_at: datetime = field(default_factory=datetime.now)
    last_harvest: Optional[datetime] = None
    cycle_count: int = 0
    current_flowers: int = 0  # Estimated from observations
    harvest_readiness: float = 0.0  # 0.0-1.0
    state_entered_at: datetime = field(default_factory=datetime.now)
    
    def days_in_state(self, current_time: datetime) -> float:
        """Calculate days spent in current state."""
        delta = current_time - self.state_entered_at
        return delta.total_seconds() / (24 * 60 * 60)


@dataclass
class Robot:
    """Represents a robot."""
    id: str
    type: RobotType
    status: RobotStatus = RobotStatus.IDLE
    capabilities: Dict[str, float] = field(default_factory=dict)
    current_task: Optional[str] = None  # task_id
    utilization: float = 0.0  # 0.0-1.0
    location: str = "base_station"
    
    def __post_init__(self):
        """Set default capabilities based on type."""
        if not self.capabilities:
            if self.type == RobotType.HARVEST:
                self.capabilities = {
                    "harvest_rate": 1000.0,  # flowers/hour
                    "move_rate": 0.0,
                    "observation_rate": 0.0,
                }
            elif self.type == RobotType.LOGISTICS:
                self.capabilities = {
                    "harvest_rate": 0.0,
                    "move_rate": 20.0,  # trays/hour
                    "observation_rate": 0.0,
                }
            else:  # MULTI
                self.capabilities = {
                    "harvest_rate": 800.0,
                    "move_rate": 15.0,
                    "observation_rate": 50.0,  # observations/hour
                }


@dataclass
class Dryer:
    """Represents a drying unit."""
    id: str
    capacity_kg_fresh_per_day: float = 4.0  # 3-5 kg/day
    status: DryerStatus = DryerStatus.IDLE
    current_batch_id: Optional[str] = None
    energy_kwh_per_kg_fresh: float = 0.5  # Small vs greenhouse, but tracked


@dataclass
class Sensor:
    """Represents a sensor/camera."""
    id: str
    type: str  # "vision", "environmental"
    coverage: List[str] = field(default_factory=list)  # tray_ids or zone_ids
    observation_rate: float = 10.0  # observations/hour
    error_rate: float = 0.05  # false positive/negative rate


@dataclass
class CormInventory:
    """Tracks corm (bulb) inventory and economics."""
    total_corms: int = 0
    by_state: Dict[str, int] = field(default_factory=lambda: {
        "dormant": 0,
        "planted": 0,
        "excess": 0,
    })
    multiplication_rate: float = 1.5  # Conservative: 1.5× per year
    discard_rate: float = 0.25  # 25% per year
    initial_cost_per_corm: float = 0.40  # €0.40
    sale_price_per_corm: float = 0.30  # €0.30 (conservative)
    
    def get_excess_corms(self) -> int:
        """Calculate excess corms available for sale."""
        return self.by_state.get("excess", 0)
    
    def multiply(self, current_time: datetime) -> int:
        """
        Apply annual multiplication.
        Returns new corm count after multiplication.
        """
        # This is called annually, so apply multiplication rate
        new_total = int(self.total_corms * self.multiplication_rate)
        new_corms = new_total - self.total_corms
        self.total_corms = new_total
        self.by_state["excess"] = self.by_state.get("excess", 0) + new_corms
        return new_corms
    
    def discard(self, count: int):
        """Discard corms (annual maintenance)."""
        discard_count = int(self.total_corms * self.discard_rate)
        discard_count = min(discard_count, count)
        self.total_corms -= discard_count
        # Remove from excess first, then planted
        if self.by_state.get("excess", 0) >= discard_count:
            self.by_state["excess"] -= discard_count
        else:
            remaining = discard_count - self.by_state.get("excess", 0)
            self.by_state["excess"] = 0
            self.by_state["planted"] = max(0, self.by_state["planted"] - remaining)
    
    def get_capex_year_0(self) -> float:
        """Calculate initial CAPEX for corms."""
        return self.total_corms * self.initial_cost_per_corm

