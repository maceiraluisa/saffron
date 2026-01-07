import React from 'react'
import './SimulationControls.css'

interface SimulationControlsProps {
  isRunning: boolean
  onPlayPause: () => void
  onStep: () => void
  onStepMonth: () => void
  onStepYear: () => void
  onReset: () => void
  status: any
}

const SimulationControls: React.FC<SimulationControlsProps> = ({
  isRunning,
  onPlayPause,
  onStep,
  onStepMonth,
  onStepYear,
  onReset,
  status,
}) => {
  return (
    <div className="card simulation-controls">
      <h2>Simulation Controls</h2>
      <div className="controls-row">
        <button
          className={`btn btn-primary ${isRunning ? 'btn-pause' : 'btn-play'}`}
          onClick={onPlayPause}
        >
          {isRunning ? '⏸ Pause' : '▶ Play'}
        </button>
        <button className="btn btn-secondary" onClick={onStep}>
          ⏭ Step
        </button>
        <button className="btn btn-info" onClick={onStepMonth}>
          📅 +1 Month
        </button>
        <button className="btn btn-info" onClick={onStepYear}>
          📆 +1 Year
        </button>
        <button className="btn btn-danger" onClick={onReset}>
          ↻ Reset
        </button>
      </div>
      {status && (
        <div className="status-info">
          <div className="status-item">
            <span className="status-label">Time:</span>
            <span className="status-value">
              {new Date(status.current_time).toLocaleString()}
            </span>
          </div>
          <div className="status-item">
            <span className="status-label">Days Elapsed:</span>
            <span className="status-value">{status.days_elapsed?.toFixed(1)}</span>
          </div>
          <div className="status-item">
            <span className="status-label">Years Elapsed:</span>
            <span className="status-value">{status.years_elapsed?.toFixed(2)}</span>
          </div>
          <div className="status-item">
            <span className="status-label">Steps:</span>
            <span className="status-value">{status.step_count}</span>
          </div>
        </div>
      )}
    </div>
  )
}

export default SimulationControls

