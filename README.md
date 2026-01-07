# Farm Digital Twin Simulation Engine

A crop-agnostic simulation engine for saffron cultivation, designed for investor demos, scenario modeling, unit economics, and operational feasibility.

## Architecture

- **Simulation Engine**: Python (event-sourced, deterministic)
- **API**: FastAPI
- **Frontend**: React + TypeScript
- **Storage v1**: CSV exports + in-memory state

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Installation

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### Running

```bash
# Start backend (from backend/)
uvicorn main:app --reload

# Start frontend (from frontend/)
npm run dev
```

## Baseline Scenario

- **Target**: 100 kg dry saffron/year
- **Trays**: 22,223 trays
- **Harvest Robots**: 5 robots
- **Production**: Staggered, continuous
- **Energy**: Temperature-controlled greenhouse + artificial lighting

## Documentation

- [v1 Specification](docs/v1_spec.md)
- [Data Schemas](docs/schemas.md)

## Future Roadmap

- Omniverse / Isaac Sim integration for 3D visualization and robotic training
- Supabase/Postgres persistence adapter
- Additional crop models (strawberries, etc.)

