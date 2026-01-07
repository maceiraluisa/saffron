import axios from 'axios'

const API_BASE_URL = '/api'

export class SimulationAPI {
  private baseURL: string

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL
  }

  async initialize(config: any) {
    const response = await axios.post(`${this.baseURL}/simulation/initialize`, config)
    return response.data
  }

  async getStatus() {
    const response = await axios.get(`${this.baseURL}/simulation/status`)
    return response.data
  }

  async step(steps: number = 1) {
    const response = await axios.post(`${this.baseURL}/simulation/step`, { steps })
    return response.data
  }

  async stepByTime(days?: number, months?: number, years?: number) {
    const response = await axios.post(`${this.baseURL}/simulation/step-time`, {
      days,
      months,
      years,
    })
    return response.data
  }

  async getReport() {
    const response = await axios.get(`${this.baseURL}/simulation/report`)
    return response.data
  }

  async getKPIs() {
    const response = await axios.get(`${this.baseURL}/simulation/kpis`)
    return response.data
  }

  async getTrays(limit: number = 100, state?: string) {
    const params = new URLSearchParams()
    if (limit) params.append('limit', limit.toString())
    if (state) params.append('state', state)
    const response = await axios.get(`${this.baseURL}/simulation/entities/trays?${params}`)
    return response.data
  }

  async getRobots() {
    const response = await axios.get(`${this.baseURL}/simulation/entities/robots`)
    return response.data
  }

  async getDryers() {
    const response = await axios.get(`${this.baseURL}/simulation/entities/dryers`)
    return response.data
  }

  async getEnergyTelemetry() {
    const response = await axios.get(`${this.baseURL}/simulation/telemetry/energy`)
    return response.data
  }

  async getProductionTelemetry() {
    const response = await axios.get(`${this.baseURL}/simulation/telemetry/production`)
    return response.data
  }

  async export(outputDir: string = 'exports') {
    const response = await axios.post(`${this.baseURL}/simulation/export`, null, {
      params: { output_dir: outputDir },
    })
    return response.data
  }

  async reset() {
    const response = await axios.post(`${this.baseURL}/simulation/reset`)
    return response.data
  }
}

