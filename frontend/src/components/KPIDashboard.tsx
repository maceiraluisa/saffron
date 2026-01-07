import React from 'react'
import './KPIDashboard.css'

interface KPIDashboardProps {
  kpis: any
}

const KPIDashboard: React.FC<KPIDashboardProps> = ({ kpis }) => {
  if (!kpis) {
    return (
      <div className="card">
        <h2>KPIs</h2>
        <p>No data available. Initialize simulation to see KPIs.</p>
      </div>
    )
  }

  const formatNumber = (value: number, decimals: number = 2) => {
    if (value === null || value === undefined) return 'N/A'
    return value.toFixed(decimals)
  }

  const formatCurrency = (value: number) => {
    if (value === null || value === undefined) return 'N/A'
    return `€${value.toFixed(2)}`
  }

  return (
    <div className="kpi-dashboard">
      <h2 className="dashboard-title">Key Performance Indicators</h2>
      <div className="kpi-grid">
        <div className="kpi-card production">
          <div className="kpi-label">Production</div>
          <div className="kpi-value">{formatNumber(kpis.kg_per_year)}</div>
          <div className="kpi-unit">kg/year</div>
          <div className="kpi-subvalue">{formatNumber(kpis.kg_per_day)} kg/day</div>
        </div>

        <div className="kpi-card energy">
          <div className="kpi-label">Energy</div>
          <div className="kpi-value">{formatNumber(kpis.kwh_per_kg)}</div>
          <div className="kpi-unit">kWh/kg</div>
          <div className="kpi-subvalue">{formatNumber(kpis.kwh_per_day)} kWh/day</div>
        </div>

        <div className="kpi-card cost">
          <div className="kpi-label">Cost</div>
          <div className="kpi-value">{formatCurrency(kpis.energy_cost_per_kg)}</div>
          <div className="kpi-unit">Energy cost/kg</div>
          <div className="kpi-subvalue">{formatCurrency(kpis.total_cost_per_kg)} total/kg</div>
        </div>

        <div className="kpi-card robots">
          <div className="kpi-label">Robots</div>
          <div className="kpi-value">{kpis.robots_required}</div>
          <div className="kpi-unit">Required</div>
          <div className="kpi-subvalue">
            {formatNumber(kpis.robot_utilization * 100)}% utilization
          </div>
        </div>

        <div className="kpi-card trays">
          <div className="kpi-label">Trays Flowering</div>
          <div className="kpi-value">{kpis.trays_flowering}</div>
          <div className="kpi-unit">Active</div>
          <div className="kpi-subvalue">{formatNumber(kpis.flowers_per_day)} flowers/day</div>
        </div>

        <div className="kpi-card capex">
          <div className="kpi-label">CAPEX</div>
          <div className="kpi-value">{formatCurrency(kpis.capex_year_0)}</div>
          <div className="kpi-unit">Year 0</div>
          <div className="kpi-subvalue">
            Year 2+: {formatCurrency(kpis.capex_year_2_plus)}
          </div>
        </div>
      </div>

      {kpis.bottlenecks && kpis.bottlenecks.length > 0 && (
        <div className="bottlenecks">
          <h3>⚠️ Bottlenecks</h3>
          <ul>
            {kpis.bottlenecks.map((bottleneck: string, idx: number) => (
              <li key={idx}>{bottleneck}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

export default KPIDashboard

