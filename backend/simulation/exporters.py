"""CSV export functionality."""

import csv
import json
from datetime import datetime
from typing import Dict, List
from pathlib import Path

from .engine import SimulationEngine
from .events import EventType


def export_events(engine: SimulationEngine, filepath: str):
    """Export events to CSV."""
    engine.event_store.export_to_csv(filepath)


def export_telemetry(engine: SimulationEngine, filepath: str):
    """Export telemetry (time-series data) to CSV."""
    # Group by day
    telemetry_data = []
    
    for day, kwh in sorted(engine.daily_energy_kwh.items()):
        # Count trays by phase for this day
        trays_by_phase = {}
        for tray in engine.trays.values():
            phase_name = tray.state.value
            trays_by_phase[phase_name] = trays_by_phase.get(phase_name, 0) + 1
        
        telemetry_data.append({
            "date": day.isoformat(),
            "kwh": kwh,
            **{f"trays_{phase}": count for phase, count in trays_by_phase.items()},
        })
    
    if not telemetry_data:
        return
    
    # Get all unique keys
    all_keys = set()
    for row in telemetry_data:
        all_keys.update(row.keys())
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=sorted(all_keys))
        writer.writeheader()
        writer.writerows(telemetry_data)


def export_kpis(engine: SimulationEngine, filepath: str, interval_days: float = 1.0):
    """Export KPIs to CSV."""
    # For now, export current KPIs
    # In a full implementation, would track KPIs over time
    kpis = engine.get_kpis()
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=sorted(kpis.keys()))
        writer.writeheader()
        writer.writerow(kpis)


def export_batches(engine: SimulationEngine, filepath: str):
    """Export drying batch records to CSV."""
    batch_data = []
    
    for batch_id, batch in engine.drying_batches.items():
        row = {
            "batch_id": batch_id,
            "fresh_weight_kg": batch.get("fresh_weight_kg", 0),
            "dry_weight_kg": batch.get("dry_weight_kg", 0),
            "started_at": batch.get("started_at", "").isoformat() if isinstance(batch.get("started_at"), datetime) else str(batch.get("started_at", "")),
            "completed_at": batch.get("completed_at", "").isoformat() if isinstance(batch.get("completed_at"), datetime) else str(batch.get("completed_at", "")),
            "status": batch.get("status", ""),
            "dryer_id": batch.get("dryer_id", ""),
        }
        batch_data.append(row)
    
    if not batch_data:
        # Write header only
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                "batch_id", "fresh_weight_kg", "dry_weight_kg",
                "started_at", "completed_at", "status", "dryer_id"
            ])
            writer.writeheader()
        return
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=sorted(batch_data[0].keys()))
        writer.writeheader()
        writer.writerows(batch_data)


def export_corm_inventory(engine: SimulationEngine, filepath: str):
    """Export corm inventory over time to CSV."""
    # For now, export current state
    # In full implementation, would track over time
    inventory = engine.corm_inventory
    
    # Get corm events
    corm_events = engine.event_store.get_events(
        event_type=EventType.CORM_MULTIPLICATION
    ) + engine.event_store.get_events(
        event_type=EventType.CORM_DISCARDED
    ) + engine.event_store.get_events(
        event_type=EventType.CORM_SOLD
    )
    
    inventory_data = []
    
    # Current state
    inventory_data.append({
        "timestamp": engine.clock.current_time.isoformat(),
        "total_corms": inventory.total_corms,
        "dormant": inventory.by_state.get("dormant", 0),
        "planted": inventory.by_state.get("planted", 0),
        "excess": inventory.by_state.get("excess", 0),
        "event_type": "current",
    })
    
    # Historical events
    for event in sorted(corm_events, key=lambda e: e.timestamp):
        payload = event.payload
        if event.event_type == EventType.CORM_MULTIPLICATION:
            inventory_data.append({
                "timestamp": event.timestamp.isoformat(),
                "total_corms": payload.get("new_count", 0),
                "dormant": 0,
                "planted": 0,
                "excess": payload.get("multiplied_by", 0),
                "event_type": "multiplication",
            })
        elif event.event_type == EventType.CORM_DISCARDED:
            inventory_data.append({
                "timestamp": event.timestamp.isoformat(),
                "total_corms": inventory.total_corms,  # Approximate
                "dormant": 0,
                "planted": 0,
                "excess": -payload.get("corm_count", 0),
                "event_type": "discarded",
            })
    
    if not inventory_data:
        return
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            "timestamp", "total_corms", "dormant", "planted", "excess", "event_type"
        ])
        writer.writeheader()
        writer.writerows(inventory_data)


def export_all(engine: SimulationEngine, output_dir: str):
    """Export all data to CSV files."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    export_events(engine, str(output_path / "events.csv"))
    export_telemetry(engine, str(output_path / "telemetry.csv"))
    export_kpis(engine, str(output_path / "kpis.csv"))
    export_batches(engine, str(output_path / "batches.csv"))
    export_corm_inventory(engine, str(output_path / "corm_inventory.csv"))

