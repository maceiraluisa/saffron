"""FastAPI main application."""

from collections import Counter
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Optional, List
import uuid

from simulation.engine import SimulationEngine
from simulation.exporters import export_all

app = FastAPI(title="Farm Digital Twin Simulation Engine")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global simulation instance (in production, use proper state management)
simulation: Optional[SimulationEngine] = None


class ScenarioConfig(BaseModel):
    """Scenario configuration."""
    scenario_id: Optional[str] = None
    name: str = "Baseline 100kg/year"
    target_kg_per_year: float = 100.0
    energy_price_per_kwh: float = 0.10
    yield_multiplier: float = 1.0
    robot_speed_multiplier: float = 1.0
    vision_error_rate: float = 0.05
    harvest_loss_rate: float = 0.0
    drying_loss_rate: float = 0.0
    qa_reject_rate: float = 0.0
    corm_multiplication_rate: float = 1.5
    corm_discard_rate: float = 0.25
    seed: int = 42
    step_days: float = 1.0
    num_harvest_robots: int = 5
    num_logistics_robots: int = 2
    num_dryers: int = 1
    num_sensors: int = 10


class StepRequest(BaseModel):
    """Request to step simulation."""
    steps: int = 1


class StepTimeRequest(BaseModel):
    """Request to step simulation by time period."""
    days: Optional[float] = None
    months: Optional[float] = None
    years: Optional[float] = None


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Farm Digital Twin Simulation Engine API"}


@app.post("/simulation/initialize")
async def initialize_simulation(config: ScenarioConfig):
    """Initialize a new simulation."""
    global simulation
    
    scenario_dict = config.dict()
    if not scenario_dict.get("scenario_id"):
        scenario_dict["scenario_id"] = str(uuid.uuid4())
    
    simulation = SimulationEngine(scenario=scenario_dict)
    
    return {
        "scenario_id": scenario_dict["scenario_id"],
        "status": "initialized",
        "trays": len(simulation.trays),
        "robots": len(simulation.robots),
        "dryers": len(simulation.dryers),
    }


@app.get("/simulation/status")
async def get_status():
    """Get simulation status."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    return {
        "current_time": simulation.clock.current_time.isoformat(),
        "days_elapsed": simulation.clock.get_days_elapsed(),
        "years_elapsed": simulation.clock.get_years_elapsed(),
        "step_count": simulation.clock.step_count,
    }


@app.post("/simulation/step")
async def step_simulation(request: StepRequest):
    """Step simulation forward."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    for _ in range(request.steps):
        simulation.step()
    
    return {
        "current_time": simulation.clock.current_time.isoformat(),
        "days_elapsed": simulation.clock.get_days_elapsed(),
        "steps_executed": request.steps,
    }


@app.post("/simulation/step-time")
async def step_simulation_by_time(request: StepTimeRequest):
    """Step simulation forward by time period (days, months, or years)."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    if request.days:
        target_days = request.days
    elif request.months:
        target_days = request.months * 30.44  # Average days per month
    elif request.years:
        target_days = request.years * 365.25
    else:
        raise HTTPException(status_code=400, detail="Must specify days, months, or years")
    
    current_days = simulation.clock.get_days_elapsed()
    target_days_total = current_days + target_days
    
    steps_per_day = 1.0 / simulation.scenario.get("step_days", 1.0)
    steps_needed = int(target_days * steps_per_day)
    
    steps_executed = 0
    for _ in range(steps_needed):
        simulation.step()
        steps_executed += 1
        # Stop if we've reached or exceeded target
        if simulation.clock.get_days_elapsed() >= target_days_total:
            break
    
    return {
        "current_time": simulation.clock.current_time.isoformat(),
        "days_elapsed": simulation.clock.get_days_elapsed(),
        "steps_executed": steps_executed,
        "time_advanced_days": simulation.clock.get_days_elapsed() - current_days,
    }


@app.get("/simulation/kpis")
async def get_kpis():
    """Get current KPIs."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    return simulation.get_kpis()


@app.get("/simulation/report")
async def get_report():
    """Get a detailed simulation report (used by the frontend report panel)."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")

    kpis = simulation.get_kpis()

    # Harvest events count (matches /simulation/telemetry/production)
    from simulation.events import EventType

    harvest_events = simulation.event_store.get_events(event_type=EventType.FLOWERS_HARVESTED)

    trays_by_state = Counter(t.state.value for t in simulation.trays.values())
    drying_batches_completed = sum(
        1 for batch in simulation.drying_batches.values() if batch.get("status") == "completed"
    )

    total_kwh = sum(simulation.daily_energy_kwh.values())
    energy_price = simulation.scenario.get("energy_price_per_kwh", 0.10)

    return {
        "simulation_time": {
            "current_time": simulation.clock.current_time.isoformat(),
            "days_elapsed": simulation.clock.get_days_elapsed(),
            "years_elapsed": simulation.clock.get_years_elapsed(),
            "step_count": simulation.clock.step_count,
        },
        "production": {
            "total_flowers_harvested": simulation.total_flowers_harvested,
            "total_fresh_weight_kg": simulation.total_fresh_weight_kg,
            "total_dry_weight_kg": simulation.total_dry_weight_kg,
            "kg_per_day": kpis.get("kg_per_day", 0.0),
            "kg_per_year": kpis.get("kg_per_year", 0.0),
            "flowers_per_day": kpis.get("flowers_per_day", 0.0),
            "harvest_events_count": len(harvest_events),
        },
        "energy": {
            "total_kwh": total_kwh,
            "kwh_per_day": kpis.get("kwh_per_day", 0.0),
            "kwh_per_year": kpis.get("kwh_per_year", 0.0),
            "kwh_per_kg": kpis.get("kwh_per_kg", 0.0),
            "energy_cost_per_kg": kpis.get("energy_cost_per_kg", 0.0),
            "total_energy_cost": total_kwh * energy_price,
            "by_phase": {
                phase.value: kwh for phase, kwh in simulation.energy_by_phase.items()
            },
        },
        "operations": {
            "total_trays": len(simulation.trays),
            "trays_flowering": kpis.get("trays_flowering", 0),
            "total_robots": len(simulation.robots),
            "robots_required": kpis.get("robots_required", 0),
            "robot_utilization": kpis.get("robot_utilization", 0.0),
            "drying_batches_completed": drying_batches_completed,
            "trays_by_state": dict(trays_by_state),
            "bottlenecks": kpis.get("bottlenecks", []),
        },
        "economics": {
            "capex_year_0": kpis.get("capex_year_0", 0.0),
            "capex_year_2_plus": kpis.get("capex_year_2_plus", 0.0),
            "corm_revenue": kpis.get("corm_revenue", 0.0),
            "total_energy_cost": kpis.get("total_energy_cost", 0.0),
            "total_cost_per_kg": kpis.get("total_cost_per_kg", 0.0),
            "corm_inventory": {
                "total_corms": simulation.corm_inventory.total_corms,
                "by_state": simulation.corm_inventory.by_state,
            },
        },
        "scenario": simulation.scenario,
    }


@app.get("/simulation/entities/trays")
async def get_trays(limit: int = 100, state: Optional[str] = None):
    """Get tray entities."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    trays = list(simulation.trays.values())
    
    if state:
        trays = [t for t in trays if t.state.value == state]
    
    trays = trays[:limit]
    
    return {
        "trays": [
            {
                "id": t.id,
                "state": t.state.value,
                "location": t.location,
                "corm_count": t.corm_count,
                "current_flowers": t.current_flowers,
                "harvest_readiness": t.harvest_readiness,
                "days_in_state": t.days_in_state(simulation.clock.current_time),
            }
            for t in trays
        ],
        "total": len(simulation.trays),
    }


@app.get("/simulation/entities/robots")
async def get_robots():
    """Get robot entities."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    return {
        "robots": [
            {
                "id": r.id,
                "type": r.type.value,
                "status": r.status.value,
                "capabilities": r.capabilities,
                "utilization": r.utilization,
                "current_task": r.current_task,
                "location": r.location,
            }
            for r in simulation.robots.values()
        ],
    }


@app.get("/simulation/entities/dryers")
async def get_dryers():
    """Get dryer entities."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    return {
        "dryers": [
            {
                "id": d.id,
                "status": d.status.value,
                "capacity_kg_fresh_per_day": d.capacity_kg_fresh_per_day,
                "current_batch_id": d.current_batch_id,
            }
            for d in simulation.dryers.values()
        ],
    }


@app.get("/simulation/telemetry/energy")
async def get_energy_telemetry():
    """Get energy telemetry."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    return {
        "daily_energy": {
            day.isoformat(): kwh
            for day, kwh in sorted(simulation.daily_energy_kwh.items())
        },
        "energy_by_phase": {
            phase.value: kwh
            for phase, kwh in simulation.energy_by_phase.items()
        },
    }


@app.get("/simulation/telemetry/production")
async def get_production_telemetry():
    """Get production telemetry."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    # Get harvest events
    from simulation.events import EventType
    harvest_events = simulation.event_store.get_events(
        event_type=EventType.FLOWERS_HARVESTED
    )
    
    return {
        "total_flowers_harvested": simulation.total_flowers_harvested,
        "total_fresh_weight_kg": simulation.total_fresh_weight_kg,
        "total_dry_weight_kg": simulation.total_dry_weight_kg,
        "harvest_events_count": len(harvest_events),
    }


@app.post("/simulation/export")
async def export_simulation(output_dir: str = "exports"):
    """Export simulation data to CSV."""
    if simulation is None:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    export_all(simulation, output_dir)
    
    return {
        "status": "exported",
        "output_dir": output_dir,
        "files": [
            "events.csv",
            "telemetry.csv",
            "kpis.csv",
            "batches.csv",
            "corm_inventory.csv",
        ],
    }


@app.post("/simulation/reset")
async def reset_simulation():
    """Reset simulation."""
    global simulation
    simulation = None
    return {"status": "reset"}

