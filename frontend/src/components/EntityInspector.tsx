import React, { useState, useEffect } from 'react'
import { SimulationAPI } from '../api'
import './EntityInspector.css'

interface EntityInspectorProps {
  api: SimulationAPI
}

const EntityInspector: React.FC<EntityInspectorProps> = ({ api }) => {
  const [activeTab, setActiveTab] = useState<'trays' | 'robots' | 'dryers'>('trays')
  const [trays, setTrays] = useState<any>(null)
  const [robots, setRobots] = useState<any>(null)
  const [dryers, setDryers] = useState<any>(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [traysData, robotsData, dryersData] = await Promise.all([
          api.getTrays(50),
          api.getRobots(),
          api.getDryers(),
        ])
        setTrays(traysData)
        setRobots(robotsData)
        setDryers(dryersData)
      } catch (error) {
        console.error('Failed to fetch entities:', error)
      }
    }

    fetchData()
    const interval = setInterval(fetchData, 3000) // Update every 3 seconds
    return () => clearInterval(interval)
  }, [api])

  return (
    <div className="card entity-inspector">
      <h2>Entity Inspector</h2>
      <div className="tabs">
        <button
          className={`tab ${activeTab === 'trays' ? 'active' : ''}`}
          onClick={() => setActiveTab('trays')}
        >
          Trays ({trays?.total || 0})
        </button>
        <button
          className={`tab ${activeTab === 'robots' ? 'active' : ''}`}
          onClick={() => setActiveTab('robots')}
        >
          Robots ({robots?.robots?.length || 0})
        </button>
        <button
          className={`tab ${activeTab === 'dryers' ? 'active' : ''}`}
          onClick={() => setActiveTab('dryers')}
        >
          Dryers ({dryers?.dryers?.length || 0})
        </button>
      </div>

      <div className="entity-content">
        {activeTab === 'trays' && (
          <div className="entity-list">
            {trays?.trays?.slice(0, 20).map((tray: any) => (
              <div key={tray.id} className="entity-item">
                <div className="entity-header">
                  <span className="entity-id">{tray.id}</span>
                  <span className={`entity-state state-${tray.state}`}>{tray.state}</span>
                </div>
                <div className="entity-details">
                  <div>Flowers: {tray.current_flowers}</div>
                  <div>Readiness: {(tray.harvest_readiness * 100).toFixed(0)}%</div>
                  <div>Days in state: {tray.days_in_state?.toFixed(1)}</div>
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'robots' && (
          <div className="entity-list">
            {robots?.robots?.map((robot: any) => (
              <div key={robot.id} className="entity-item">
                <div className="entity-header">
                  <span className="entity-id">{robot.id}</span>
                  <span className={`entity-state state-${robot.status}`}>{robot.status}</span>
                </div>
                <div className="entity-details">
                  <div>Type: {robot.type}</div>
                  <div>Utilization: {(robot.utilization * 100).toFixed(0)}%</div>
                  <div>Task: {robot.current_task || 'None'}</div>
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'dryers' && (
          <div className="entity-list">
            {dryers?.dryers?.map((dryer: any) => (
              <div key={dryer.id} className="entity-item">
                <div className="entity-header">
                  <span className="entity-id">{dryer.id}</span>
                  <span className={`entity-state state-${dryer.status}`}>{dryer.status}</span>
                </div>
                <div className="entity-details">
                  <div>Capacity: {dryer.capacity_kg_fresh_per_day} kg/day</div>
                  <div>Batch: {dryer.current_batch_id || 'None'}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default EntityInspector

