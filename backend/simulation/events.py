"""Event definitions for event-sourced architecture."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum


class EventType(Enum):
    """Event type enumeration."""
    # Tray events
    TRAY_CREATED = "TrayCreated"
    TRAY_STATE_TRANSITION = "TrayStateTransition"
    TRAY_MOVED = "TrayMoved"
    FLOWERS_OBSERVED = "FlowersObserved"
    FLOWERS_HARVESTED = "FlowersHarvested"
    
    # Robot events
    ROBOT_TASK_STARTED = "RobotTaskStarted"
    ROBOT_TASK_COMPLETED = "RobotTaskCompleted"
    ROBOT_TASK_FAILED = "RobotTaskFailed"
    ROBOT_STATUS_CHANGED = "RobotStatusChanged"
    
    # Production events
    DRYING_BATCH_STARTED = "DryingBatchStarted"
    DRYING_BATCH_COMPLETED = "DryingBatchCompleted"
    PACKAGING_LOT_CREATED = "PackagingLotCreated"
    
    # Corm events
    CORM_MULTIPLICATION = "CormMultiplication"
    CORM_DISCARDED = "CormDiscarded"
    CORM_SOLD = "CormSold"
    
    # Energy events
    ENERGY_CONSUMED = "EnergyConsumed"
    ENERGY_COST_CALCULATED = "EnergyCostCalculated"


@dataclass
class Event:
    """Base event class."""
    event_id: str
    event_type: EventType
    timestamp: datetime
    entity_id: Optional[str] = None
    payload: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for serialization."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "entity_id": self.entity_id,
            "payload": self.payload,
        }


class EventStore:
    """Stores and manages events."""
    
    def __init__(self):
        self.events: List[Event] = []
    
    def append(self, event: Event):
        """Add event to store."""
        self.events.append(event)
    
    def get_events(
        self,
        event_type: Optional[EventType] = None,
        entity_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[Event]:
        """Query events with filters."""
        results = self.events
        
        if event_type:
            results = [e for e in results if e.event_type == event_type]
        
        if entity_id:
            results = [e for e in results if e.entity_id == entity_id]
        
        if start_time:
            results = [e for e in results if e.timestamp >= start_time]
        
        if end_time:
            results = [e for e in results if e.timestamp <= end_time]
        
        return results
    
    def clear(self):
        """Clear all events."""
        self.events.clear()
    
    def export_to_csv(self, filepath: str):
        """Export events to CSV."""
        import csv
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            if not self.events:
                return
            
            writer = csv.DictWriter(f, fieldnames=[
                "event_id", "event_type", "timestamp", "entity_id", "payload"
            ])
            writer.writeheader()
            
            for event in self.events:
                row = event.to_dict()
                # Convert payload to JSON string for CSV
                import json
                row["payload"] = json.dumps(row["payload"])
                writer.writerow(row)

