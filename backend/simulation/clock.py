"""Simulation clock for discrete time steps."""

from datetime import datetime, timedelta
from typing import Optional


class SimulationClock:
    """Manages simulation time with configurable step size."""
    
    def __init__(
        self,
        start_time: Optional[datetime] = None,
        step_minutes: int = 60,
        step_days: Optional[float] = None,
    ):
        """
        Initialize simulation clock.
        
        Args:
            start_time: Starting datetime (defaults to now)
            step_minutes: Minutes per simulation step
            step_days: Alternative: days per step (overrides step_minutes)
        """
        self.start_time = start_time or datetime.now()
        self.current_time = self.start_time
        
        if step_days is not None:
            self.step_minutes = int(step_days * 24 * 60)
        else:
            self.step_minutes = step_minutes
        
        self.step_delta = timedelta(minutes=self.step_minutes)
        self.step_count = 0
    
    def step(self) -> datetime:
        """Advance simulation by one step."""
        self.current_time += self.step_delta
        self.step_count += 1
        return self.current_time
    
    def step_by(self, steps: int) -> datetime:
        """Advance simulation by multiple steps."""
        for _ in range(steps):
            self.step()
        return self.current_time
    
    def get_days_elapsed(self) -> float:
        """Get total days elapsed since start."""
        delta = self.current_time - self.start_time
        return delta.total_seconds() / (24 * 60 * 60)
    
    def get_years_elapsed(self) -> float:
        """Get total years elapsed since start."""
        return self.get_days_elapsed() / 365.25
    
    def reset(self, start_time: Optional[datetime] = None):
        """Reset clock to start."""
        if start_time:
            self.start_time = start_time
        self.current_time = self.start_time
        self.step_count = 0

