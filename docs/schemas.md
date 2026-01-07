# Data Schemas

## Entity Schemas

### Tray
```python
{
    "id": str,
    "area_m2": float,  # 0.72
    "corm_count": int,  # 450
    "state": str,  # enum: dormant, rooting, vegetative, induction, flowering, harvest, post_harvest
    "location": str,  # zone identifier
    "created_at": datetime,
    "last_harvest": datetime | None,
    "cycle_count": int,
    "current_flowers": int,  # estimated from observations
    "harvest_readiness": float,  # 0.0-1.0
}
```

### Robot
```python
{
    "id": str,
    "type": str,  # "harvest", "logistics", "multi"
    "status": str,  # "idle", "working", "maintenance", "charging"
    "capabilities": {
        "harvest_rate": float,  # flowers/hour
        "move_rate": float,  # trays/hour
        "observation_rate": float,  # observations/hour
    },
    "current_task": Task | None,
    "utilization": float,  # 0.0-1.0
    "location": str,
}
```

### Dryer
```python
{
    "id": str,
    "capacity_kg_fresh_per_day": float,  # 3-5
    "status": str,  # "idle", "drying", "cooling", "maintenance"
    "current_batch_id": str | None,
    "energy_kwh_per_kg_fresh": float,
}
```

### Sensor
```python
{
    "id": str,
    "type": str,  # "vision", "environmental"
    "coverage": list[str],  # tray_ids or zone_ids
    "observation_rate": float,  # observations/hour
    "error_rate": float,  # false positive/negative rate
}
```

### Corm Inventory
```python
{
    "total_corms": int,
    "by_state": {
        "dormant": int,
        "planted": int,
        "excess": int,
    },
    "multiplication_rate": float,  # 1.5
    "discard_rate": float,  # 0.25
    "initial_cost_per_corm": float,  # 0.40
    "sale_price_per_corm": float,  # 0.30
}
```

## Event Schemas

### Base Event
```python
{
    "event_id": str,
    "event_type": str,
    "timestamp": datetime,
    "entity_id": str | None,
    "payload": dict,
}
```

### TrayStateTransition
```python
{
    "event_type": "TrayStateTransition",
    "entity_id": str,  # tray_id
    "payload": {
        "tray_id": str,
        "from_state": str,
        "to_state": str,
        "timestamp": datetime,
    }
}
```

### FlowersHarvested
```python
{
    "event_type": "FlowersHarvested",
    "entity_id": str,  # tray_id
    "payload": {
        "tray_id": str,
        "flower_count": int,
        "fresh_weight_g": float,
        "timestamp": datetime,
    }
}
```

### RobotTaskCompleted
```python
{
    "event_type": "RobotTaskCompleted",
    "entity_id": str,  # robot_id
    "payload": {
        "robot_id": str,
        "task_type": str,
        "target_id": str,
        "duration_minutes": float,
        "timestamp": datetime,
    }
}
```

### EnergyConsumed
```python
{
    "event_type": "EnergyConsumed",
    "entity_id": None,
    "payload": {
        "phase": str,
        "kwh": float,
        "tray_count": int,
        "timestamp": datetime,
    }
}
```

## Task Schemas

### Base Task
```python
{
    "task_id": str,
    "task_type": str,
    "entity_id": str,  # robot_id
    "target_id": str,  # tray_id, batch_id, etc.
    "status": str,  # "pending", "in_progress", "completed", "failed"
    "created_at": datetime,
    "started_at": datetime | None,
    "completed_at": datetime | None,
    "duration_minutes": float | None,
    "priority": int,
}
```

### Harvest Task
```python
{
    "task_type": "harvest",
    "target_id": str,  # tray_id
    "estimated_flowers": int,
    "estimated_duration_minutes": float,
}
```

### MoveTray Task
```python
{
    "task_type": "move_tray",
    "target_id": str,  # tray_id
    "from_location": str,
    "to_location": str,
    "estimated_duration_minutes": float,
}
```

## Scenario Schema

```python
{
    "scenario_id": str,
    "name": str,
    "target_kg_per_year": float,  # 100
    "energy_price_per_kwh": float,  # €/kWh
    "yield_multiplier": float,  # 1.0
    "robot_speed_multiplier": float,  # 1.0
    "vision_error_rate": float,  # 0.05
    "harvest_loss_rate": float,  # 0.0-0.1
    "drying_loss_rate": float,  # 0.0-0.1
    "qa_reject_rate": float,  # 0.0-0.05
    "corm_multiplication_rate": float,  # 1.5
    "corm_discard_rate": float,  # 0.25
    "seed": int,  # for determinism
}
```

## Phase Recipe Schema

```python
{
    "phase": str,
    "duration_days": float,
    "lighting_kwh_per_m2_per_day": float,
    "hvac_kwh_per_m2_per_day": float,
    "risk_accumulation_rate": float,  # per day
    "transition_conditions": {
        "min_duration_days": float,
        "max_duration_days": float,
        "required_conditions": list[str],
    }
}
```

## KPI Schema

```python
{
    "timestamp": datetime,
    "kg_per_year": float,
    "kg_per_day": float,
    "flowers_per_day": int,
    "trays_flowering": int,
    "kwh_per_day": float,
    "kwh_per_year": float,
    "kwh_per_kg": float,
    "energy_cost_per_kg": float,
    "robots_required": int,
    "robot_utilization": float,
    "bottlenecks": list[str],
    "tray_throughput_per_day": float,
    "drying_capacity_utilization": float,
    "capex_year_0": float,
    "capex_year_2_plus": float,
    "corm_revenue": float,
    "total_energy_cost": float,
    "total_cost_per_kg": float,
}
```

