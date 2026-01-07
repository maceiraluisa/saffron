# Farm Digital Twin Simulation Engine v1 Specification

## Overview
A crop-agnostic simulation engine for saffron cultivation, designed for investor demos, scenario modeling, unit economics, and operational feasibility. This v1 is a flat, non-3D simulation with React UI + Python engine.

## Architecture Principles

### Event-Sourced Design
- All significant state changes are events
- Deterministic replay via seed
- Events are immutable and timestamped
- Full history enables audit trails and debugging

### Entity-Capability-Task Model
- **Entities**: Trays, Robots, Dryers, Sensors, Corms
- **Capabilities**: What entities can do (harvest, move, observe, dry)
- **Tasks**: Concrete work items with duration, queues, failure modes

### Simulation Time
- Discrete time steps (configurable: minutes or days)
- Fast-forward capability for demos
- Real-time visualization support
- Deterministic with seed control

## Core Entities

### Tray
- **ID**: Unique identifier
- **Area**: 0.72 m² (fixed)
- **Corm Count**: 450 corms (625 corms/m² × 0.72 m²)
- **State**: Current growth phase
- **Location**: Storage zone identifier
- **Metadata**: Creation date, last harvest, cycle count

### Growth Phases (State Machine)
1. **Dormant/Storage**: No active growth, minimal energy
2. **Rooting**: Dry phase, no irrigation, low energy
3. **Vegetative**: Active growth, moderate energy
4. **Induction**: Flower preparation, moderate-high energy
5. **Flowering**: 10-day window, high energy, harvest-ready
6. **Harvest**: Active harvesting period
7. **Post-Harvest/Recovery**: Energy recovery phase
8. **Dormant**: Return to storage

Each phase has:
- Duration (days)
- Lighting profile (kWh/m²/day)
- HVAC profile (kWh/m²/day)
- Risk accumulation rate
- Transition conditions

### Harvest Robot
- **ID**: Unique identifier
- **Type**: Harvest, Logistics, or Multi-purpose
- **Status**: Idle, Working, Maintenance, Charging
- **Capabilities**: 
  - Harvest flowers (flowers/hour)
  - Move trays (trays/hour)
  - Vision observation (observations/hour)
- **Utilization**: Current workload percentage
- **Location**: Current zone/station

### Dryer
- **ID**: Unique identifier
- **Capacity**: kg fresh/day
- **Status**: Idle, Drying, Cooling, Maintenance
- **Current Batch**: Batch ID if active
- **Energy Profile**: kWh/kg fresh

### Sensor/Camera
- **ID**: Unique identifier
- **Type**: Vision, Environmental (temp, humidity, light)
- **Coverage**: Tray IDs or zones
- **Observation Rate**: Observations/hour
- **Error Rate**: False positive/negative rates

### Corm Inventory
- **Total Corms**: Count in circulation
- **By State**: Dormant, Planted, Excess
- **Multiplication Rate**: 1.5× per year (conservative)
- **Discard Rate**: 25% per year
- **Cost Basis**: Initial purchase cost
- **Sale Price**: Secondary revenue (conservative)

## Events

### Tray Events
- `TrayCreated(tray_id, corm_count, initial_state)`
- `TrayStateTransition(tray_id, from_state, to_state, timestamp)`
- `TrayMoved(tray_id, from_location, to_location, timestamp)`
- `FlowersObserved(tray_id, estimated_count, confidence, timestamp)`
- `FlowersHarvested(tray_id, flower_count, timestamp)`

### Robot Events
- `RobotTaskStarted(robot_id, task_type, target_id, timestamp)`
- `RobotTaskCompleted(robot_id, task_type, target_id, duration, timestamp)`
- `RobotTaskFailed(robot_id, task_type, target_id, reason, timestamp)`
- `RobotStatusChanged(robot_id, from_status, to_status, timestamp)`

### Production Events
- `DryingBatchStarted(batch_id, fresh_weight, timestamp)`
- `DryingBatchCompleted(batch_id, dry_weight, quality_score, timestamp)`
- `PackagingLotCreated(lot_id, batch_ids, weight, timestamp)`

### Corm Events
- `CormMultiplication(corm_count, new_count, timestamp)`
- `CormDiscarded(corm_count, reason, timestamp)`
- `CormSold(corm_count, revenue, timestamp)`

### Energy Events
- `EnergyConsumed(phase, kWh, timestamp)`
- `EnergyCostCalculated(kWh, cost, tariff, timestamp)`

## Tasks

### Harvest Task
- **Type**: Harvest
- **Target**: Tray ID
- **Duration**: Based on flower count and robot speed
- **Prerequisites**: Tray in flowering phase, vision confirmation
- **Output**: Flower count harvested

### Tray Movement Task
- **Type**: MoveTray
- **Target**: Tray ID
- **From/To**: Location identifiers
- **Duration**: Based on distance and logistics throughput
- **Prerequisites**: Tray available, destination available

### Vision Observation Task
- **Type**: Observe
- **Target**: Tray ID or zone
- **Duration**: Fixed per observation
- **Output**: Estimated flower count, confidence score

### Drying Task
- **Type**: Dry
- **Target**: Batch ID
- **Duration**: Based on batch size and dryer capacity
- **Output**: Dry weight, quality metrics

## Scenarios

### Baseline Scenario (100 kg/year)
- Target: 100 kg dry saffron/year
- Trays: 22,223 trays
- Harvest robots: 5 robots
- Logistics: Goods-to-robot system
- Energy tariff: Configurable
- Vision error rate: 5%
- Robot utilization: 70%

### Scenario Parameters
- Energy price (€/kWh)
- Yield multiplier (0.8× to 1.2×)
- Robot speed multiplier
- Vision error rate
- Loss rates (harvest, drying, QA)
- Corm multiplication rate
- Discard rate

## KPIs

### Production KPIs
- **kg/year**: Annual dry saffron output
- **kg/day**: Daily dry saffron output
- **Flowers/day**: Daily flower harvest
- **Trays flowering**: Current trays in flowering phase
- **Harvest efficiency**: Actual vs expected

### Energy KPIs
- **kWh/day**: Daily energy consumption
- **kWh/year**: Annual energy consumption
- **kWh/kg**: Energy per kg dry saffron
- **Cost/kg**: Energy cost per kg (tariff-dependent)

### Operational KPIs
- **Robots required**: Minimum robots for target throughput
- **Robot utilization**: Average robot utilization %
- **Bottlenecks**: Phase or resource constraints
- **Tray throughput**: Trays processed per day
- **Drying capacity utilization**: Dryer usage %

### Economic KPIs
- **CAPEX (Year 0)**: Initial corm purchase
- **CAPEX (Year 2+)**: Corm purchases (should collapse)
- **Corm revenue**: Secondary revenue from excess corms
- **Energy cost**: Annual energy expenditure
- **Total cost/kg**: All-in cost per kg

## Data Exports

### events.csv
- All events with timestamps, entity IDs, event types, payloads

### telemetry.csv
- Time-series data: energy, tray counts by phase, robot status, etc.

### kpis.csv
- Aggregated KPIs per time period (daily, weekly, monthly)

### batches.csv
- Drying batch records: inputs, outputs, quality scores

### corm_inventory.csv
- Corm inventory over time: counts, multiplication events, sales

## Future Integration Points

### Omniverse / Isaac Sim
- Entity IDs map to 3D assets
- Events trigger animations/visualizations
- Tasks become robot trajectories
- Vision observations become camera feeds
- Physics simulation for tray movement, robot dynamics

### Storage v2 (Supabase/Postgres)
- Persistence adapter pattern
- Events table with JSONB payloads
- Time-series tables for telemetry
- Query interface for historical analysis

## Implementation Notes

### Determinism
- All random operations use seeded RNG
- Event ordering is deterministic
- Replay produces identical results

### Performance
- Engine must run 1 year in seconds
- Efficient state updates
- Lazy evaluation where possible
- Batch processing for large entity sets

### Extensibility
- Crop-agnostic phase definitions
- Pluggable energy models
- Configurable robot types
- Modular task system

