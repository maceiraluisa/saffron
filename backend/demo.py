"""Demo script for running baseline scenario."""

from simulation.engine import SimulationEngine
from simulation.exporters import export_all

def run_baseline_demo():
    """Run baseline 100 kg/year scenario."""
    print("🌱 Initializing Farm Digital Twin Simulation Engine...")
    print("=" * 60)
    
    # Baseline scenario
    scenario = {
        "scenario_id": "baseline_100kg",
        "name": "Baseline 100kg/year",
        "target_kg_per_year": 100.0,
        "energy_price_per_kwh": 0.10,
        "yield_multiplier": 1.0,
        "robot_speed_multiplier": 1.0,
        "vision_error_rate": 0.05,
        "harvest_loss_rate": 0.0,
        "drying_loss_rate": 0.0,
        "qa_reject_rate": 0.0,
        "corm_multiplication_rate": 1.5,
        "corm_discard_rate": 0.25,
        "seed": 42,
        "step_days": 1.0,
        "num_harvest_robots": 5,
        "num_logistics_robots": 2,
        "num_dryers": 1,
        "num_sensors": 10,
    }
    
    engine = SimulationEngine(scenario=scenario)
    
    print(f"✅ Initialized:")
    print(f"   - Trays: {len(engine.trays):,}")
    print(f"   - Robots: {len(engine.robots)}")
    print(f"   - Dryers: {len(engine.dryers)}")
    print(f"   - Sensors: {len(engine.sensors)}")
    print(f"   - Total Corms: {engine.corm_inventory.total_corms:,}")
    print()
    
    # Run for 1 year
    print("🚀 Running simulation for 1 year...")
    print("=" * 60)
    
    days_to_simulate = 365
    steps_per_day = int(1.0 / scenario["step_days"])
    total_steps = days_to_simulate * steps_per_day
    
    # Run in chunks and print progress
    chunk_size = 30  # Print every 30 days
    for day in range(0, days_to_simulate, chunk_size):
        steps = min(chunk_size * steps_per_day, total_steps - engine.clock.step_count)
        for _ in range(steps):
            engine.step()
        
        kpis = engine.get_kpis()
        print(f"Day {engine.clock.get_days_elapsed():.0f}: "
              f"kg/year={kpis['kg_per_year']:.2f}, "
              f"kWh/kg={kpis['kwh_per_kg']:.2f}, "
              f"Trays flowering={kpis['trays_flowering']}")
    
    # Final KPIs
    print()
    print("=" * 60)
    print("📊 FINAL RESULTS")
    print("=" * 60)
    
    kpis = engine.get_kpis()
    
    print("\n📈 Production KPIs:")
    print(f"   kg/year: {kpis['kg_per_year']:.2f}")
    print(f"   kg/day: {kpis['kg_per_day']:.2f}")
    print(f"   Flowers/day: {kpis['flowers_per_day']:.0f}")
    print(f"   Total dry weight: {kpis['total_dry_weight_kg']:.2f} kg")
    
    print("\n⚡ Energy KPIs:")
    print(f"   kWh/day: {kpis['kwh_per_day']:.2f}")
    print(f"   kWh/year: {kpis['kwh_per_year']:.2f}")
    print(f"   kWh/kg: {kpis['kwh_per_kg']:.2f}")
    print(f"   Energy cost/kg: €{kpis['energy_cost_per_kg']:.2f}")
    
    print("\n🤖 Operational KPIs:")
    print(f"   Robots required: {kpis['robots_required']}")
    print(f"   Robot utilization: {kpis['robot_utilization']*100:.1f}%")
    print(f"   Trays flowering: {kpis['trays_flowering']}")
    
    if kpis['bottlenecks']:
        print(f"   ⚠️  Bottlenecks: {', '.join(kpis['bottlenecks'])}")
    
    print("\n💰 Economic KPIs:")
    print(f"   CAPEX Year 0: €{kpis['capex_year_0']:,.2f}")
    print(f"   CAPEX Year 2+: €{kpis['capex_year_2_plus']:,.2f}")
    print(f"   Total cost/kg: €{kpis['total_cost_per_kg']:.2f}")
    
    print("\n📦 Events:")
    print(f"   Total events: {len(engine.event_store.events):,}")
    
    # Export
    print("\n💾 Exporting data to CSV...")
    export_all(engine, "exports")
    print("   ✅ Exported to exports/")
    print("      - events.csv")
    print("      - telemetry.csv")
    print("      - kpis.csv")
    print("      - batches.csv")
    print("      - corm_inventory.csv")
    
    print("\n" + "=" * 60)
    print("✅ Demo complete!")
    print("=" * 60)


if __name__ == "__main__":
    run_baseline_demo()

