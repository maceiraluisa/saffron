"""Task system for robots and automation."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum
import uuid


class TaskType(Enum):
    """Task types."""
    HARVEST = "harvest"
    MOVE_TRAY = "move_tray"
    OBSERVE = "observe"
    DRY = "dry"


class TaskStatus(Enum):
    """Task status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    """Represents a task."""
    task_id: str
    task_type: TaskType
    entity_id: str  # robot_id or dryer_id
    target_id: str  # tray_id, batch_id, etc.
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_minutes: Optional[float] = None
    priority: int = 5  # 1-10, higher = more urgent
    estimated_duration_minutes: float = 0.0
    metadata: dict = field(default_factory=dict)
    
    # Task-specific fields
    from_location: Optional[str] = None  # For move_tray
    to_location: Optional[str] = None  # For move_tray
    estimated_flowers: Optional[int] = None  # For harvest


class TaskQueue:
    """Manages task queues."""
    
    def __init__(self):
        self.tasks: list[Task] = []
    
    def add(self, task: Task):
        """Add task to queue."""
        self.tasks.append(task)
        # Sort by priority (higher first), then creation time
        self.tasks.sort(key=lambda t: (-t.priority, t.created_at))
    
    def get_next(self, task_type: Optional[TaskType] = None) -> Optional[Task]:
        """Get next pending task, optionally filtered by type."""
        for task in self.tasks:
            if task.status == TaskStatus.PENDING:
                if task_type is None or task.task_type == task_type:
                    return task
        return None
    
    def get_by_id(self, task_id: str) -> Optional[Task]:
        """Get task by ID."""
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        return None
    
    def remove(self, task_id: str) -> bool:
        """Remove task from queue."""
        for i, task in enumerate(self.tasks):
            if task.task_id == task_id:
                self.tasks.pop(i)
                return True
        return False
    
    def get_pending_count(self, task_type: Optional[TaskType] = None) -> int:
        """Count pending tasks."""
        count = 0
        for task in self.tasks:
            if task.status == TaskStatus.PENDING:
                if task_type is None or task.task_type == task_type:
                    count += 1
        return count


def create_harvest_task(
    robot_id: str,
    tray_id: str,
    estimated_flowers: int,
    harvest_rate: float,  # flowers/hour
    priority: int = 7,
) -> Task:
    """Create a harvest task."""
    duration_minutes = (estimated_flowers / harvest_rate) * 60 if harvest_rate > 0 else 30.0
    
    return Task(
        task_id=str(uuid.uuid4()),
        task_type=TaskType.HARVEST,
        entity_id=robot_id,
        target_id=tray_id,
        priority=priority,
        estimated_duration_minutes=duration_minutes,
        estimated_flowers=estimated_flowers,
    )


def create_move_tray_task(
    robot_id: str,
    tray_id: str,
    from_location: str,
    to_location: str,
    move_rate: float,  # trays/hour
    priority: int = 5,
) -> Task:
    """Create a tray movement task."""
    # Assume fixed time per move (simplified)
    duration_minutes = (1.0 / move_rate) * 60 if move_rate > 0 else 3.0
    
    return Task(
        task_id=str(uuid.uuid4()),
        task_type=TaskType.MOVE_TRAY,
        entity_id=robot_id,
        target_id=tray_id,
        priority=priority,
        estimated_duration_minutes=duration_minutes,
        from_location=from_location,
        to_location=to_location,
    )


def create_observe_task(
    robot_id: str,
    tray_id: str,
    observation_rate: float,  # observations/hour
    priority: int = 3,
) -> Task:
    """Create an observation task."""
    duration_minutes = (1.0 / observation_rate) * 60 if observation_rate > 0 else 6.0
    
    return Task(
        task_id=str(uuid.uuid4()),
        task_type=TaskType.OBSERVE,
        entity_id=robot_id,
        target_id=tray_id,
        priority=priority,
        estimated_duration_minutes=duration_minutes,
    )

