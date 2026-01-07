"""Main simulation engine."""

import random
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict

from .clock import SimulationClock
from .entities import (
    Tray, Robot, Dryer, Sensor, CormInventory,
    TrayState, RobotStatus, RobotType, DryerStatus
)
from .events import Event, EventStore, EventType
from .phases import get_phase_recipe, get_next_phase, BASELINE_PHASE_RECIPES
from .tasks import (
    Task, TaskQueue, TaskType, TaskStatus,
    create_harvest_task, create_move_tray_task, create_observe_task
)


class SimulationEngine:
    """Main simulation engine."""
    
    def __init__(
        self,
        scenario: Dict,
        seed: Optional[int] = None,
    ):
        """
        Initialize simulation engine.
        
        Args:
            scenario: Scenario configuration dict
            seed: Random seed for determinism
        """
        self.scenario = scenario
        self.seed = seed or scenario.get("seed", 42)
        random.seed(self.seed)
        
        # Core components
        self.clock = SimulationClock(step_days=scenario.get("step_days", 1.0))
        self.event_store = EventStore()
        
        # Entities
        self.trays: Dict[str, Tray] = {}
        self.robots: Dict[str, Robot] = {}
        self.dryers: Dict[str, Dryer] = {}
        self.sensors: Dict[str, Sensor] = {}
        self.corm_inventory = CormInventory()
        
        # Task system
        self.task_queue = TaskQueue()
        self.active_tasks: Dict[str, Task] = {}  # task_id -> task
        
        # Production tracking
        self.total_flowers_harvested = 0
        self.total_fresh_weight_kg = 0.0
        self.total_dry_weight_kg = 0.0
        self.drying_batches: Dict[str, Dict] = {}
        self.packaging_lots: List[Dict] = []
        
        # Energy tracking
        self.daily_energy_kwh: Dict[datetime, float] = defaultdict(float)
        self.energy_by_phase: Dict[TrayState, float] = defaultdict(float)
        
        # Initialize scenario
        self._initialize_scenario()
    
    def _initialize_scenario(self):
        """Initialize entities based on scenario."""
        target_kg_per_year = self.scenario.get("target_kg_per_year", 100.0)
        
        # Calculate required trays
        # 200,000 flowers = 1 kg dry saffron
        # 900 flowers per tray per cycle
        # 1 cycle per year
        flowers_per_tray_per_year = 900
        kg_per_tray_per_year = flowers_per_tray_per_year / 200000.0
        trays_needed = int(target_kg_per_year / kg_per_tray_per_year)
        
        # Apply yield multiplier
        yield_mult = self.scenario.get("yield_multiplier", 1.0)
        trays_needed = int(trays_needed / yield_mult)
        
        # Create trays
        for i in range(trays_needed):
            tray_id = f"tray_{i:06d}"
            tray = Tray(
                id=tray_id,
                state=TrayState.DORMANT,
                location="storage",
            )
            self.trays[tray_id] = tray
            self._emit_event(EventType.TRAY_CREATED, tray_id, {
                "tray_id": tray_id,
                "corm_count": tray.corm_count,
                "initial_state": tray.state.value,
            })
        
        # Initialize corm inventory
        total_corms = sum(t.corm_count for t in self.trays.values())
        self.corm_inventory.total_corms = total_corms
        self.corm_inventory.by_state["planted"] = total_corms
        
        # Create harvest robots
        num_robots = self.scenario.get("num_harvest_robots", 5)
        for i in range(num_robots):
            robot_id = f"robot_harvest_{i:03d}"
            robot = Robot(
                id=robot_id,
                type=RobotType.HARVEST,
            )
            # Apply speed multiplier
            speed_mult = self.scenario.get("robot_speed_multiplier", 1.0)
            robot.capabilities["harvest_rate"] *= speed_mult
            self.robots[robot_id] = robot
        
        # Create logistics robots (optional, can be same as harvest)
        num_logistics = self.scenario.get("num_logistics_robots", 2)
        for i in range(num_logistics):
            robot_id = f"robot_logistics_{i:03d}"
            robot = Robot(
                id=robot_id,
                type=RobotType.LOGISTICS,
            )
            self.robots[robot_id] = robot
        
        # Create dryers
        num_dryers = self.scenario.get("num_dryers", 1)
        for i in range(num_dryers):
            dryer_id = f"dryer_{i:03d}"
            dryer = Dryer(id=dryer_id)
            self.dryers[dryer_id] = dryer
        
        # Create vision sensors
        num_sensors = self.scenario.get("num_sensors", 10)
        for i in range(num_sensors):
            sensor_id = f"sensor_vision_{i:03d}"
            sensor = Sensor(
                id=sensor_id,
                type="vision",
                observation_rate=10.0,
                error_rate=self.scenario.get("vision_error_rate", 0.05),
            )
            self.sensors[sensor_id] = sensor
        
        # Stagger tray initialization for continuous production
        self._stagger_tray_production()
    
    def _stagger_tray_production(self):
        """Initialize trays in staggered phases for continuous production."""
        # Target: ~61 trays/day enter flowering
        # ~610 trays flowering simultaneously (10-day window)
        total_trays = len(self.trays)
        days_per_year = 365.25
        
        # Distribute trays across the year
        trays_per_day = total_trays / days_per_year
        
        # Phase durations (approximate)
        phase_durations = {
            TrayState.DORMANT: 0,  # Variable
            TrayState.ROOTING: 30,
            TrayState.VEGETATIVE: 60,
            TrayState.INDUCTION: 20,
            TrayState.FLOWERING: 10,
            TrayState.HARVEST: 10,
            TrayState.POST_HARVEST: 30,
        }
        
        total_cycle_days = sum(phase_durations.values()) - phase_durations[TrayState.DORMANT]
        
        # Assign initial states to trays
        tray_list = list(self.trays.values())
        random.shuffle(tray_list)
        
        for i, tray in enumerate(tray_list):
            # Calculate days offset
            days_offset = (i / trays_per_day) % total_cycle_days
            
            # Determine initial state based on offset
            if days_offset < phase_durations[TrayState.ROOTING]:
                tray.state = TrayState.ROOTING
                tray.state_entered_at = self.clock.start_time - timedelta(
                    days=days_offset
                )
            elif days_offset < phase_durations[TrayState.ROOTING] + phase_durations[TrayState.VEGETATIVE]:
                tray.state = TrayState.VEGETATIVE
                tray.state_entered_at = self.clock.start_time - timedelta(
                    days=days_offset
                )
            elif days_offset < phase_durations[TrayState.ROOTING] + phase_durations[TrayState.VEGETATIVE] + phase_durations[TrayState.INDUCTION]:
                tray.state = TrayState.INDUCTION
                tray.state_entered_at = self.clock.start_time - timedelta(
                    days=days_offset
                )
            elif days_offset < phase_durations[TrayState.ROOTING] + phase_durations[TrayState.VEGETATIVE] + phase_durations[TrayState.INDUCTION] + phase_durations[TrayState.FLOWERING]:
                tray.state = TrayState.FLOWERING
                tray.state_entered_at = self.clock.start_time - timedelta(
                    days=days_offset
                )
            else:
                tray.state = TrayState.POST_HARVEST
                tray.state_entered_at = self.clock.start_time - timedelta(
                    days=days_offset
                )
    
    def _emit_event(
        self,
        event_type: EventType,
        entity_id: Optional[str],
        payload: Dict,
    ):
        """Emit an event."""
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            timestamp=self.clock.current_time,
            entity_id=entity_id,
            payload=payload,
        )
        self.event_store.append(event)
    
    def step(self):
        """Execute one simulation step."""
        # Update tray states
        self._update_tray_states()
        
        # Process vision observations
        self._process_vision_observations()
        
        # Process robot tasks
        self._process_robot_tasks()
        
        # Process drying
        self._process_drying()
        
        # Calculate energy
        self._calculate_energy()
        
        # Advance clock
        self.clock.step()
        
        # Annual corm operations
        if self.clock.get_days_elapsed() % 365.25 < self.clock.step_minutes / (24 * 60):
            self._process_annual_corm_operations()
    
    def _update_tray_states(self):
        """Update tray states based on phase durations."""
        for tray in self.trays.values():
            recipe = get_phase_recipe(tray.state)
            days_in_state = tray.days_in_state(self.clock.current_time)
            
            # Check if phase transition is needed
            if recipe.duration_days > 0 and days_in_state >= recipe.duration_days:
                next_phase = get_next_phase(tray.state)
                if next_phase:
                    old_state = tray.state
                    tray.state = next_phase
                    tray.state_entered_at = self.clock.current_time
                    
                    self._emit_event(EventType.TRAY_STATE_TRANSITION, tray.id, {
                        "tray_id": tray.id,
                        "from_state": old_state.value,
                        "to_state": next_phase.value,
                    })
    
    def _process_vision_observations(self):
        """Process vision observations for trays."""
        # Simplified: observe flowering trays periodically
        for sensor in self.sensors.values():
            if sensor.type != "vision":
                continue
            
            # Sample trays to observe (simplified)
            flowering_trays = [
                t for t in self.trays.values()
                if t.state == TrayState.FLOWERING
            ]
            
            if not flowering_trays:
                continue
            
            # Observe a subset
            num_observations = int(sensor.observation_rate * (self.clock.step_minutes / 60))
            observed = random.sample(
                flowering_trays,
                min(num_observations, len(flowering_trays))
            )
            
            for tray in observed:
                # Estimate flowers (with error)
                true_flowers = tray.corm_count * 2  # 2 flowers per corm (baseline)
                error = random.gauss(0, sensor.error_rate * true_flowers)
                estimated = max(0, int(true_flowers + error))
                
                confidence = max(0.0, min(1.0, 1.0 - abs(error) / true_flowers if true_flowers > 0 else 0.5))
                
                tray.current_flowers = estimated
                tray.harvest_readiness = min(1.0, estimated / (tray.corm_count * 2))
                
                self._emit_event(EventType.FLOWERS_OBSERVED, tray.id, {
                    "tray_id": tray.id,
                    "estimated_count": estimated,
                    "confidence": confidence,
                })
                
                # Create harvest task if ready
                if tray.harvest_readiness >= 0.3 and tray.state == TrayState.FLOWERING:
                    # Find available harvest robot
                    for robot in self.robots.values():
                        if (robot.type == RobotType.HARVEST or robot.type == RobotType.MULTI) and \
                           robot.status == RobotStatus.IDLE:
                            task = create_harvest_task(
                                robot.id,
                                tray.id,
                                estimated,
                                robot.capabilities.get("harvest_rate", 1000.0),
                            )
                            self.task_queue.add(task)
                            break
    
    def _process_robot_tasks(self):
        """Process robot tasks."""
        # Complete active tasks
        completed_tasks = []
        for task_id, task in list(self.active_tasks.items()):
            if task.status == TaskStatus.IN_PROGRESS and task.started_at:
                elapsed = (self.clock.current_time - task.started_at).total_seconds() / 60
                if elapsed >= task.estimated_duration_minutes:
                    task.status = TaskStatus.COMPLETED
                    task.completed_at = self.clock.current_time
                    task.duration_minutes = elapsed
                    
                    robot = self.robots.get(task.entity_id)
                    if robot:
                        robot.status = RobotStatus.IDLE
                        robot.current_task = None
                    
                    # Handle task completion
                    if task.task_type == TaskType.HARVEST:
                        self._complete_harvest_task(task)
                    elif task.task_type == TaskType.MOVE_TRAY:
                        self._complete_move_tray_task(task)
                    
                    completed_tasks.append(task_id)
                    self._emit_event(EventType.ROBOT_TASK_COMPLETED, task.entity_id, {
                        "robot_id": task.entity_id,
                        "task_type": task.task_type.value,
                        "target_id": task.target_id,
                        "duration_minutes": elapsed,
                    })
        
        # Remove completed tasks
        for task_id in completed_tasks:
            del self.active_tasks[task_id]
        
        # Start new tasks
        for robot in self.robots.values():
            if robot.status == RobotStatus.IDLE:
                # Find task for this robot
                if robot.type == RobotType.HARVEST:
                    task = self.task_queue.get_next(TaskType.HARVEST)
                elif robot.type == RobotType.LOGISTICS:
                    task = self.task_queue.get_next(TaskType.MOVE_TRAY)
                else:  # MULTI
                    task = self.task_queue.get_next()  # Any task
                
                if task:
                    task.status = TaskStatus.IN_PROGRESS
                    task.started_at = self.clock.current_time
                    robot.status = RobotStatus.WORKING
                    robot.current_task = task.task_id
                    self.active_tasks[task.task_id] = task
                    
                    self._emit_event(EventType.ROBOT_TASK_STARTED, robot.id, {
                        "robot_id": robot.id,
                        "task_type": task.task_type.value,
                        "target_id": task.target_id,
                    })
    
    def _complete_harvest_task(self, task: Task):
        """Complete a harvest task."""
        tray = self.trays.get(task.target_id)
        if not tray:
            return
        
        # Harvest flowers (with loss rate)
        loss_rate = self.scenario.get("harvest_loss_rate", 0.0)
        flowers_harvested = int(task.estimated_flowers * (1 - loss_rate))
        
        # Fresh weight: ~8.25 g per 1000 flowers (6:1 dry ratio, 1kg dry = 200k flowers)
        fresh_weight_g = (flowers_harvested / 200000.0) * 1000.0 * 6.0
        
        self.total_flowers_harvested += flowers_harvested
        self.total_fresh_weight_kg += fresh_weight_g / 1000.0
        
        tray.current_flowers = max(0, tray.current_flowers - flowers_harvested)
        tray.last_harvest = self.clock.current_time
        
        self._emit_event(EventType.FLOWERS_HARVESTED, tray.id, {
            "tray_id": tray.id,
            "flower_count": flowers_harvested,
            "fresh_weight_g": fresh_weight_g,
        })
        
        # Queue for drying
        self._queue_for_drying(fresh_weight_g / 1000.0)
    
    def _complete_move_tray_task(self, task: Task):
        """Complete a tray movement task."""
        tray = self.trays.get(task.target_id)
        if not tray:
            return
        
        old_location = tray.location
        tray.location = task.to_location
        
        self._emit_event(EventType.TRAY_MOVED, tray.id, {
            "tray_id": tray.id,
            "from_location": old_location,
            "to_location": task.to_location,
        })
    
    def _queue_for_drying(self, fresh_weight_kg: float):
        """Queue fresh saffron for drying."""
        # Find available dryer
        for dryer in self.dryers.values():
            if dryer.status == DryerStatus.IDLE:
                batch_id = str(uuid.uuid4())
                self.drying_batches[batch_id] = {
                    "batch_id": batch_id,
                    "fresh_weight_kg": fresh_weight_kg,
                    "started_at": self.clock.current_time,
                    "dryer_id": dryer.id,
                    "status": "drying",
                }
                dryer.status = DryerStatus.DRYING
                dryer.current_batch_id = batch_id
                
                self._emit_event(EventType.DRYING_BATCH_STARTED, dryer.id, {
                    "batch_id": batch_id,
                    "fresh_weight_kg": fresh_weight_kg,
                })
                return
    
    def _process_drying(self):
        """Process drying batches."""
        for batch_id, batch in list(self.drying_batches.items()):
            if batch["status"] != "drying":
                continue
            
            dryer = self.dryers.get(batch["dryer_id"])
            if not dryer:
                continue
            
            # Check if drying is complete
            # Drying takes ~1 day for small batches
            elapsed_days = (self.clock.current_time - batch["started_at"]).total_seconds() / (24 * 60 * 60)
            if elapsed_days >= 1.0:
                # Apply drying loss
                loss_rate = self.scenario.get("drying_loss_rate", 0.0)
                dry_weight_kg = batch["fresh_weight_kg"] * (1 - loss_rate) / 6.0  # 6:1 ratio
                
                # QA check
                qa_reject_rate = self.scenario.get("qa_reject_rate", 0.0)
                if random.random() < qa_reject_rate:
                    # Rejected, could rework
                    dry_weight_kg *= 0.9  # Assume 10% recovery
                
                self.total_dry_weight_kg += dry_weight_kg
                
                batch["status"] = "completed"
                batch["dry_weight_kg"] = dry_weight_kg
                batch["completed_at"] = self.clock.current_time
                
                dryer.status = DryerStatus.IDLE
                dryer.current_batch_id = None
                
                self._emit_event(EventType.DRYING_BATCH_COMPLETED, dryer.id, {
                    "batch_id": batch_id,
                    "dry_weight_kg": dry_weight_kg,
                    "quality_score": 1.0 - qa_reject_rate,
                })
    
    def _calculate_energy(self):
        """Calculate energy consumption for current step."""
        # Group trays by phase
        trays_by_phase = defaultdict(int)
        for tray in self.trays.values():
            trays_by_phase[tray.state] += 1
        
        # Calculate energy per phase
        total_kwh = 0.0
        for phase, count in trays_by_phase.items():
            recipe = get_phase_recipe(phase)
            area_m2 = count * 0.72  # per tray
            kwh_per_day = area_m2 * recipe.get_total_energy_per_m2_per_day()
            kwh_per_step = kwh_per_day * (self.clock.step_minutes / (24 * 60))
            
            total_kwh += kwh_per_step
            self.energy_by_phase[phase] += kwh_per_step
        
        # Add dryer energy
        for dryer in self.dryers.values():
            if dryer.status == DryerStatus.DRYING:
                batch = self.drying_batches.get(dryer.current_batch_id)
                if batch:
                    kwh = batch["fresh_weight_kg"] * dryer.energy_kwh_per_kg_fresh
                    kwh_per_step = kwh * (self.clock.step_minutes / (24 * 60))
                    total_kwh += kwh_per_step
        
        # Track daily energy
        day_key = self.clock.current_time.date()
        self.daily_energy_kwh[day_key] += total_kwh
        
        self._emit_event(EventType.ENERGY_CONSUMED, None, {
            "kwh": total_kwh,
            "timestamp": self.clock.current_time.isoformat(),
        })
    
    def _process_annual_corm_operations(self):
        """Process annual corm multiplication and discard."""
        # Multiplication
        new_corms = self.corm_inventory.multiply(self.clock.current_time)
        if new_corms > 0:
            self._emit_event(EventType.CORM_MULTIPLICATION, None, {
                "old_count": self.corm_inventory.total_corms - new_corms,
                "new_count": self.corm_inventory.total_corms,
                "multiplied_by": new_corms,
            })
        
        # Discard
        discard_count = int(self.corm_inventory.total_corms * self.corm_inventory.discard_rate)
        if discard_count > 0:
            self.corm_inventory.discard(discard_count)
            self._emit_event(EventType.CORM_DISCARDED, None, {
                "corm_count": discard_count,
                "reason": "annual_maintenance",
            })
    
    def get_kpis(self) -> Dict:
        """Calculate current KPIs."""
        days_elapsed = self.clock.get_days_elapsed()
        years_elapsed = self.clock.get_years_elapsed()
        
        if days_elapsed == 0:
            days_elapsed = 1.0
        
        # Production KPIs
        kg_per_day = self.total_dry_weight_kg / days_elapsed
        kg_per_year = kg_per_day * 365.25
        flowers_per_day = self.total_flowers_harvested / days_elapsed
        
        trays_flowering = sum(1 for t in self.trays.values() if t.state == TrayState.FLOWERING)
        
        # Energy KPIs
        total_kwh = sum(self.daily_energy_kwh.values())
        kwh_per_day = total_kwh / days_elapsed if days_elapsed > 0 else 0
        kwh_per_year = kwh_per_day * 365.25
        kwh_per_kg = kwh_per_day / kg_per_day if kg_per_day > 0 else 0
        
        energy_price = self.scenario.get("energy_price_per_kwh", 0.10)
        energy_cost_per_kg = kwh_per_kg * energy_price
        total_energy_cost = total_kwh * energy_price
        
        # Operational KPIs
        robot_utilization = sum(r.utilization for r in self.robots.values()) / len(self.robots) if self.robots else 0.0
        
        # Calculate robots required (simplified)
        target_kg_per_year = self.scenario.get("target_kg_per_year", 100.0)
        flowers_per_year = target_kg_per_year * 200000
        flowers_per_day_target = flowers_per_year / 365.25
        harvest_rate = self.robots[list(self.robots.keys())[0]].capabilities.get("harvest_rate", 1000.0) if self.robots else 1000.0
        robots_required = int((flowers_per_day_target / harvest_rate) / 16 / 0.7) + 1  # 16h/day, 70% utilization
        
        # Bottlenecks (simplified)
        bottlenecks = []
        if trays_flowering < 500:
            bottlenecks.append("insufficient_flowering_trays")
        if self.task_queue.get_pending_count(TaskType.HARVEST) > 100:
            bottlenecks.append("harvest_backlog")
        
        # Economic KPIs
        capex_year_0 = self.corm_inventory.get_capex_year_0()
        capex_year_2_plus = 0.0  # Should collapse after year 1
        if years_elapsed >= 1.0:
            # After year 1, corm purchases should be minimal
            capex_year_2_plus = 0.0
        
        corm_revenue = 0.0  # Could calculate from sales
        
        total_cost_per_kg = (total_energy_cost + capex_year_0 / max(1, years_elapsed)) / max(1, self.total_dry_weight_kg)
        
        return {
            "timestamp": self.clock.current_time.isoformat(),
            "days_elapsed": days_elapsed,
            "years_elapsed": years_elapsed,
            "kg_per_year": kg_per_year,
            "kg_per_day": kg_per_day,
            "flowers_per_day": flowers_per_day,
            "trays_flowering": trays_flowering,
            "kwh_per_day": kwh_per_day,
            "kwh_per_year": kwh_per_year,
            "kwh_per_kg": kwh_per_kg,
            "energy_cost_per_kg": energy_cost_per_kg,
            "total_energy_cost": total_energy_cost,
            "robots_required": robots_required,
            "robot_utilization": robot_utilization,
            "bottlenecks": bottlenecks,
            "total_dry_weight_kg": self.total_dry_weight_kg,
            "capex_year_0": capex_year_0,
            "capex_year_2_plus": capex_year_2_plus,
            "corm_revenue": corm_revenue,
            "total_cost_per_kg": total_cost_per_kg,
        }

