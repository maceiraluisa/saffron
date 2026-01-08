import React, { useState, useEffect } from 'react'
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'
import { SimulationAPI } from '../api'
import './Charts.css'

interface ChartsProps {
  api: SimulationAPI
}

const Charts: React.FC<ChartsProps> = ({ api }) => {
  const [energyData, setEnergyData] = useState<any[]>([])
  const [productionData, setProductionData] = useState<any>(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const energy = await api.getEnergyTelemetry()
        const production = await api.getProductionTelemetry()

        // Transform energy data
        const energyChartData = Object.entries(energy.daily_energy || {}).map(([date, kwh]) => ({
          date: new Date(date).toLocaleDateString(),
          kWh: kwh,
        }))

        setEnergyData(energyChartData)
        setProductionData(production)
      } catch (error) {
        console.error('Failed to fetch chart data:', error)
      }
    }

    fetchData()
    const interval = setInterval(fetchData, 5000) // Update every 5 seconds
    return () => clearInterval(interval)
  }, [api])

  const traysByState: Record<string, number> = productionData?.trays_by_state || {}
  const phaseData = [
    { phase: 'Dormant', trays: traysByState.dormant || 0 },
    { phase: 'Rooting', trays: traysByState.rooting || 0 },
    { phase: 'Vegetative', trays: traysByState.vegetative || 0 },
    { phase: 'Induction', trays: traysByState.induction || 0 },
    { phase: 'Flowering', trays: traysByState.flowering || 0 },
    { phase: 'Harvest', trays: traysByState.harvest || 0 },
    { phase: 'Post-Harvest', trays: traysByState.post_harvest || 0 },
  ]

  return (
    <div className="charts-container">
      <div className="card">
        <h2>Energy Consumption</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={energyData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line
              type="monotone"
              dataKey="kWh"
              stroke="#667eea"
              strokeWidth={2}
              name="Daily Energy (kWh)"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>Trays by Phase</h2>
        {productionData && (
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={phaseData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="phase" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="trays" fill="#667eea" name="Trays" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      <div className="card">
        <h2>Production Metrics</h2>
        {productionData && (
          <div className="production-metrics">
            <div className="metric-item">
              <span className="metric-label">Total Flowers Harvested:</span>
              <span className="metric-value">
                {productionData.total_flowers_harvested?.toLocaleString()}
              </span>
            </div>
            <div className="metric-item">
              <span className="metric-label">Fresh Weight:</span>
              <span className="metric-value">
                {productionData.total_fresh_weight_kg?.toFixed(2)} kg
              </span>
            </div>
            <div className="metric-item">
              <span className="metric-label">Dry Weight:</span>
              <span className="metric-value">
                {productionData.total_dry_weight_kg?.toFixed(2)} kg
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Charts

