import React, { useState, useEffect } from 'react'
import { SimulationAPI } from '../api'
import './ReportPanel.css'

interface ReportPanelProps {
  api: SimulationAPI
  onClose: () => void
}

const ReportPanel: React.FC<ReportPanelProps> = ({ api, onClose }) => {
  const [report, setReport] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const data = await api.getReport()
        setReport(data)
      } catch (error) {
        console.error('Failed to fetch report:', error)
      } finally {
        setLoading(false)
      }
    }
    fetchReport()
  }, [api])

  const formatNumber = (value: number, decimals: number = 2) => {
    if (value === null || value === undefined) return 'N/A'
    return value.toLocaleString(undefined, { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
  }

  const formatCurrency = (value: number) => {
    if (value === null || value === undefined) return 'N/A'
    return `€${formatNumber(value, 2)}`
  }

  if (loading) {
    return (
      <div className="report-overlay">
        <div className="report-panel">
          <div className="loading">Loading report...</div>
        </div>
      </div>
    )
  }

  if (!report) {
    return (
      <div className="report-overlay">
        <div className="report-panel">
          <div className="error">Failed to load report</div>
          <button className="btn btn-secondary" onClick={onClose}>Close</button>
        </div>
      </div>
    )
  }

  const simTime = report.simulation_time
  const production = report.production
  const energy = report.energy
  const operations = report.operations
  const economics = report.economics

  return (
    <div className="report-overlay" onClick={onClose}>
      <div className="report-panel" onClick={(e) => e.stopPropagation()}>
        <div className="report-header">
          <h2>Simulation Report</h2>
          <button className="btn-close" onClick={onClose}>×</button>
        </div>

        <div className="report-content">
          <section className="report-section">
            <h3>⏱️ Simulation Time</h3>
            <div className="report-grid">
              <div className="report-item">
                <span className="label">Current Time:</span>
                <span className="value">{new Date(simTime.current_time).toLocaleString()}</span>
              </div>
              <div className="report-item">
                <span className="label">Days Elapsed:</span>
                <span className="value">{formatNumber(simTime.days_elapsed, 1)}</span>
              </div>
              <div className="report-item">
                <span className="label">Years Elapsed:</span>
                <span className="value">{formatNumber(simTime.years_elapsed, 2)}</span>
              </div>
              <div className="report-item">
                <span className="label">Steps Executed:</span>
                <span className="value">{simTime.step_count.toLocaleString()}</span>
              </div>
            </div>
          </section>

          <section className="report-section">
            <h3>📈 Production Summary</h3>
            <div className="report-grid">
              <div className="report-item">
                <span className="label">Total Dry Weight:</span>
                <span className="value">{formatNumber(production.total_dry_weight_kg)} kg</span>
              </div>
              <div className="report-item">
                <span className="label">Total Fresh Weight:</span>
                <span className="value">{formatNumber(production.total_fresh_weight_kg)} kg</span>
              </div>
              <div className="report-item">
                <span className="label">Total Flowers Harvested:</span>
                <span className="value">{production.total_flowers_harvested.toLocaleString()}</span>
              </div>
              <div className="report-item">
                <span className="label">Production Rate (kg/day):</span>
                <span className="value">{formatNumber(production.kg_per_day)}</span>
              </div>
              <div className="report-item">
                <span className="label">Production Rate (kg/year):</span>
                <span className="value">{formatNumber(production.kg_per_year)}</span>
              </div>
              <div className="report-item">
                <span className="label">Flowers per Day:</span>
                <span className="value">{formatNumber(production.flowers_per_day, 0)}</span>
              </div>
              <div className="report-item">
                <span className="label">Harvest Events:</span>
                <span className="value">{production.harvest_events_count.toLocaleString()}</span>
              </div>
            </div>
          </section>

          <section className="report-section">
            <h3>⚡ Energy Summary</h3>
            <div className="report-grid">
              <div className="report-item">
                <span className="label">Total Energy:</span>
                <span className="value">{formatNumber(energy.total_kwh)} kWh</span>
              </div>
              <div className="report-item">
                <span className="label">Energy per Day:</span>
                <span className="value">{formatNumber(energy.kwh_per_day)} kWh</span>
              </div>
              <div className="report-item">
                <span className="label">Energy per Year:</span>
                <span className="value">{formatNumber(energy.kwh_per_year)} kWh</span>
              </div>
              <div className="report-item">
                <span className="label">Energy per kg:</span>
                <span className="value">{formatNumber(energy.kwh_per_kg)} kWh</span>
              </div>
              <div className="report-item">
                <span className="label">Energy Cost per kg:</span>
                <span className="value">{formatCurrency(energy.energy_cost_per_kg)}</span>
              </div>
              <div className="report-item">
                <span className="label">Total Energy Cost:</span>
                <span className="value">{formatCurrency(energy.total_energy_cost)}</span>
              </div>
            </div>
            {Object.keys(energy.by_phase).length > 0 && (
              <div className="energy-by-phase">
                <h4>Energy by Phase:</h4>
                <div className="phase-list">
                  {Object.entries(energy.by_phase).map(([phase, kwh]: [string, any]) => (
                    <div key={phase} className="phase-item">
                      <span className="phase-name">{phase}:</span>
                      <span className="phase-value">{formatNumber(kwh)} kWh</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </section>

          <section className="report-section">
            <h3>🤖 Operations Summary</h3>
            <div className="report-grid">
              <div className="report-item">
                <span className="label">Total Trays:</span>
                <span className="value">{operations.total_trays.toLocaleString()}</span>
              </div>
              <div className="report-item">
                <span className="label">Trays Flowering:</span>
                <span className="value">{operations.trays_flowering.toLocaleString()}</span>
              </div>
              <div className="report-item">
                <span className="label">Total Robots:</span>
                <span className="value">{operations.total_robots}</span>
              </div>
              <div className="report-item">
                <span className="label">Robots Required:</span>
                <span className="value">{operations.robots_required}</span>
              </div>
              <div className="report-item">
                <span className="label">Robot Utilization:</span>
                <span className="value">{(operations.robot_utilization * 100).toFixed(1)}%</span>
              </div>
              <div className="report-item">
                <span className="label">Drying Batches Completed:</span>
                <span className="value">{operations.drying_batches_completed}</span>
              </div>
            </div>
            {Object.keys(operations.trays_by_state).length > 0 && (
              <div className="trays-by-state">
                <h4>Trays by State:</h4>
                <div className="state-list">
                  {Object.entries(operations.trays_by_state).map(([state, count]: [string, any]) => (
                    <div key={state} className="state-item">
                      <span className="state-name">{state}:</span>
                      <span className="state-value">{count.toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {operations.bottlenecks && operations.bottlenecks.length > 0 && (
              <div className="bottlenecks">
                <h4>⚠️ Bottlenecks:</h4>
                <ul>
                  {operations.bottlenecks.map((bottleneck: string, idx: number) => (
                    <li key={idx}>{bottleneck}</li>
                  ))}
                </ul>
              </div>
            )}
          </section>

          <section className="report-section">
            <h3>💰 Economics Summary</h3>
            <div className="report-grid">
              <div className="report-item">
                <span className="label">CAPEX Year 0:</span>
                <span className="value">{formatCurrency(economics.capex_year_0)}</span>
              </div>
              <div className="report-item">
                <span className="label">CAPEX Year 2+:</span>
                <span className="value">{formatCurrency(economics.capex_year_2_plus)}</span>
              </div>
              <div className="report-item">
                <span className="label">Corm Revenue:</span>
                <span className="value">{formatCurrency(economics.corm_revenue)}</span>
              </div>
              <div className="report-item">
                <span className="label">Total Energy Cost:</span>
                <span className="value">{formatCurrency(economics.total_energy_cost)}</span>
              </div>
              <div className="report-item">
                <span className="label">Total Cost per kg:</span>
                <span className="value">{formatCurrency(economics.total_cost_per_kg)}</span>
              </div>
            </div>
            <div className="corm-inventory">
              <h4>Corm Inventory:</h4>
              <div className="inventory-grid">
                <div className="inventory-item">
                  <span className="label">Total Corms:</span>
                  <span className="value">{economics.corm_inventory.total_corms.toLocaleString()}</span>
                </div>
                {Object.entries(economics.corm_inventory.by_state).map(([state, count]: [string, any]) => (
                  <div key={state} className="inventory-item">
                    <span className="label">{state}:</span>
                    <span className="value">{count.toLocaleString()}</span>
                  </div>
                ))}
              </div>
            </div>
          </section>

          <section className="report-section">
            <h3>⚙️ Scenario Configuration</h3>
            <div className="report-grid">
              <div className="report-item">
                <span className="label">Target (kg/year):</span>
                <span className="value">{formatNumber(report.scenario.target_kg_per_year)}</span>
              </div>
              <div className="report-item">
                <span className="label">Energy Price:</span>
                <span className="value">{formatCurrency(report.scenario.energy_price_per_kwh)}/kWh</span>
              </div>
            </div>
          </section>
        </div>

        <div className="report-footer">
          <button className="btn btn-primary" onClick={onClose}>Close Report</button>
        </div>
      </div>
    </div>
  )
}

export default ReportPanel

