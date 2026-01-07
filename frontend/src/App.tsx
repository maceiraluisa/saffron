import React, { useState, useEffect } from 'react'
import SimulationControls from './components/SimulationControls'
import KPIDashboard from './components/KPIDashboard'
import Charts from './components/Charts'
import EntityInspector from './components/EntityInspector'
import ScenarioPanel from './components/ScenarioPanel'
import ReportPanel from './components/ReportPanel'
import { SimulationAPI } from './api'
import './App.css'

function App() {
  const [isInitialized, setIsInitialized] = useState(false)
  const [isRunning, setIsRunning] = useState(false)
  const [kpis, setKpis] = useState<any>(null)
  const [status, setStatus] = useState<any>(null)
  const [showReport, setShowReport] = useState(false)

  const api = new SimulationAPI()

  useEffect(() => {
    checkStatus()
    const interval = setInterval(() => {
      if (isRunning) {
        stepSimulation()
        fetchKPIs()
      }
      checkStatus()
    }, 1000) // Update every second

    return () => clearInterval(interval)
  }, [isRunning])

  const checkStatus = async () => {
    try {
      const statusData = await api.getStatus()
      setStatus(statusData)
      setIsInitialized(statusData !== null)
    } catch (error) {
      setIsInitialized(false)
    }
  }

  const fetchKPIs = async () => {
    try {
      const kpiData = await api.getKPIs()
      setKpis(kpiData)
    } catch (error) {
      console.error('Failed to fetch KPIs:', error)
    }
  }

  const initializeSimulation = async (config: any) => {
    try {
      await api.initialize(config)
      setIsInitialized(true)
      await fetchKPIs()
      await checkStatus()
    } catch (error) {
      console.error('Failed to initialize simulation:', error)
    }
  }

  const stepSimulation = async () => {
    try {
      await api.step(1)
    } catch (error) {
      console.error('Failed to step simulation:', error)
    }
  }

  const handlePlayPause = () => {
    setIsRunning(!isRunning)
  }

  const handleStep = async () => {
    await stepSimulation()
    await fetchKPIs()
  }

  const handleStepMonth = async () => {
    try {
      await api.stepByTime(undefined, 1, undefined)
      await fetchKPIs()
      await checkStatus()
      // Show report after stepping
      setShowReport(true)
    } catch (error) {
      console.error('Failed to step by month:', error)
    }
  }

  const handleStepYear = async () => {
    try {
      await api.stepByTime(undefined, undefined, 1)
      await fetchKPIs()
      await checkStatus()
      // Show report after stepping
      setShowReport(true)
    } catch (error) {
      console.error('Failed to step by year:', error)
    }
  }

  const handleReset = async () => {
    try {
      await api.reset()
      setIsInitialized(false)
      setIsRunning(false)
      setKpis(null)
      setStatus(null)
    } catch (error) {
      console.error('Failed to reset simulation:', error)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Farm Digital Twin Simulation Engine</h1>
        <p>Saffron Cultivation - 100 kg/year Baseline</p>
      </header>

      <main className="app-main">
        {!isInitialized ? (
          <ScenarioPanel onInitialize={initializeSimulation} />
        ) : (
          <>
            <SimulationControls
              isRunning={isRunning}
              onPlayPause={handlePlayPause}
              onStep={handleStep}
              onStepMonth={handleStepMonth}
              onStepYear={handleStepYear}
              onReset={handleReset}
              status={status}
            />

            <KPIDashboard kpis={kpis} />

            <div className="dashboard-grid">
              <Charts api={api} />
              <EntityInspector api={api} />
            </div>

            <div className="card" style={{ marginTop: '2rem' }}>
              <button 
                className="btn btn-primary btn-large"
                onClick={() => setShowReport(true)}
              >
                📊 View Full Report
              </button>
            </div>
          </>
        )}
      </main>

      {showReport && (
        <ReportPanel api={api} onClose={() => setShowReport(false)} />
      )}
    </div>
  )
}

export default App

