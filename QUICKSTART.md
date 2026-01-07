# Quick Start Guide

## Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

## Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Running

### Option 1: Web UI (Recommended for Demos)

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Open http://localhost:3000 in your browser.

### Option 2: Command Line Demo

```bash
cd backend
python demo.py
```

This runs a full year simulation and exports CSV files to `exports/`.

## Baseline Scenario

The default scenario targets:
- **100 kg/year** dry saffron
- **22,223 trays** (staggered production)
- **5 harvest robots**
- **2 logistics robots**
- **1 dryer**
- **10 vision sensors**

## API Endpoints

Once the backend is running, visit:
- API docs: http://localhost:8000/docs
- OpenAPI spec: http://localhost:8000/openapi.json

### Key Endpoints

- `POST /simulation/initialize` - Initialize simulation with scenario config
- `GET /simulation/status` - Get current simulation status
- `POST /simulation/step` - Step simulation forward
- `GET /simulation/kpis` - Get current KPIs
- `GET /simulation/entities/trays` - Get tray entities
- `GET /simulation/entities/robots` - Get robot entities
- `POST /simulation/export` - Export data to CSV

## CSV Exports

Exports include:
- `events.csv` - All simulation events
- `telemetry.csv` - Time-series data (energy, tray counts)
- `kpis.csv` - Aggregated KPIs
- `batches.csv` - Drying batch records
- `corm_inventory.csv` - Corm inventory over time

## Customizing Scenarios

Edit scenario parameters in the frontend UI or via API:

```python
{
    "target_kg_per_year": 100.0,
    "energy_price_per_kwh": 0.10,
    "yield_multiplier": 1.0,
    "robot_speed_multiplier": 1.0,
    "vision_error_rate": 0.05,
    "num_harvest_robots": 5,
    # ... more parameters
}
```

## Troubleshooting

### Backend won't start
- Ensure Python 3.10+ is installed
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify port 8000 is available

### Frontend won't start
- Ensure Node.js 18+ is installed
- Run `npm install` in frontend directory
- Check that port 3000 is available
- Verify backend is running on port 8000

### Simulation not producing expected results
- Check scenario parameters (yield multiplier, robot speed, etc.)
- Verify target kg/year is achievable with given tray count
- Review bottlenecks in KPI dashboard

