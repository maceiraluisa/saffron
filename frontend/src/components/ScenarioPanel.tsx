import React, { useState } from 'react'
import './ScenarioPanel.css'

interface ScenarioPanelProps {
  onInitialize: (config: any) => void
}

const ScenarioPanel: React.FC<ScenarioPanelProps> = ({ onInitialize }) => {
  const [config, setConfig] = useState({
    name: 'Baseline 100kg/year',
    target_kg_per_year: 100.0,
    energy_price_per_kwh: 0.10,
    yield_multiplier: 1.0,
    robot_speed_multiplier: 1.0,
    vision_error_rate: 0.05,
    harvest_loss_rate: 0.0,
    drying_loss_rate: 0.0,
    qa_reject_rate: 0.0,
    corm_multiplication_rate: 1.5,
    corm_discard_rate: 0.25,
    seed: 42,
    step_days: 1.0,
    num_harvest_robots: 5,
    num_logistics_robots: 2,
    num_dryers: 1,
    num_sensors: 10,
  })

  const handleChange = (field: string, value: any) => {
    setConfig({ ...config, [field]: value })
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onInitialize(config)
  }

  return (
    <div className="card scenario-panel">
      <h2>Initialize Simulation</h2>
      <p className="panel-description">
        Configure the simulation scenario. The baseline targets 100 kg/year of dry saffron.
      </p>

      <form onSubmit={handleSubmit}>
        <div className="form-grid">
          <div className="form-group">
            <label>Scenario Name</label>
            <input
              type="text"
              value={config.name}
              onChange={(e) => handleChange('name', e.target.value)}
            />
          </div>

          <div className="form-group">
            <label>Target (kg/year)</label>
            <input
              type="number"
              step="0.1"
              value={config.target_kg_per_year}
              onChange={(e) => handleChange('target_kg_per_year', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Energy Price (€/kWh)</label>
            <input
              type="number"
              step="0.01"
              value={config.energy_price_per_kwh}
              onChange={(e) => handleChange('energy_price_per_kwh', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Yield Multiplier</label>
            <input
              type="number"
              step="0.1"
              value={config.yield_multiplier}
              onChange={(e) => handleChange('yield_multiplier', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Robot Speed Multiplier</label>
            <input
              type="number"
              step="0.1"
              value={config.robot_speed_multiplier}
              onChange={(e) => handleChange('robot_speed_multiplier', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Vision Error Rate</label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="1"
              value={config.vision_error_rate}
              onChange={(e) => handleChange('vision_error_rate', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Harvest Robots</label>
            <input
              type="number"
              step="1"
              value={config.num_harvest_robots}
              onChange={(e) => handleChange('num_harvest_robots', parseInt(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Logistics Robots</label>
            <input
              type="number"
              step="1"
              value={config.num_logistics_robots}
              onChange={(e) => handleChange('num_logistics_robots', parseInt(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Dryers</label>
            <input
              type="number"
              step="1"
              value={config.num_dryers}
              onChange={(e) => handleChange('num_dryers', parseInt(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label>Step Size (days)</label>
            <input
              type="number"
              step="0.1"
              value={config.step_days}
              onChange={(e) => handleChange('step_days', parseFloat(e.target.value))}
            />
          </div>
        </div>

        <button type="submit" className="btn btn-primary btn-large">
          Initialize Simulation
        </button>
      </form>
    </div>
  )
}

export default ScenarioPanel

