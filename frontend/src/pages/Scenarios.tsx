import React, { useState } from 'react'
import axios from 'axios'

interface ScenarioResult {
  scenario_id: number
  status: string
  results?: any
}

export default function Scenarios() {
  const [scenarioType, setScenarioType] = useState('RAINFALL_CHANGE')
  const [rainfallChange, setRainfallChange] = useState(-30)
  const [solarPumps, setSolarPumps] = useState(10)
  const [subsidyAmount, setSubsidyAmount] = useState(5000)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ScenarioResult | null>(null)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      let parameters: any = {}
      
      switch (scenarioType) {
        case 'RAINFALL_CHANGE':
          parameters = { rainfall_change_percent: rainfallChange }
          break
        case 'INFRASTRUCTURE':
          parameters = { solar_pumps_added: solarPumps }
          break
        case 'POLICY':
          parameters = { subsidy_amount: subsidyAmount }
          break
      }

      const response = await axios.post('http://localhost:8000/api/scenarios/submit', {
        name: `${scenarioType} Test`,
        type: scenarioType,
        parameters,
        village_id: 'default'
      })

      const scenarioId = response.data.scenario_id

      // Fetch results
      setTimeout(async () => {
        try {
          const resultsResponse = await axios.get(
            `http://localhost:8000/api/scenarios/${scenarioId}/results`
          )
          setResult(resultsResponse.data)
        } catch (err: any) {
          setError(err.response?.data?.detail || 'Failed to fetch results')
        } finally {
          setLoading(false)
        }
      }, 1000)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to submit scenario')
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-800">Scenario Simulation</h2>
        <p className="text-gray-600 mt-1">Test what-if scenarios and see predicted impacts</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Scenario Form */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Create Scenario</h3>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Scenario Type
              </label>
              <select
                value={scenarioType}
                onChange={(e) => setScenarioType(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="RAINFALL_CHANGE">Rainfall Change</option>
                <option value="INFRASTRUCTURE">Infrastructure Upgrade</option>
                <option value="POLICY">Policy Intervention</option>
              </select>
            </div>

            {scenarioType === 'RAINFALL_CHANGE' && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Rainfall Change (%)
                </label>
                <input
                  type="number"
                  value={rainfallChange}
                  onChange={(e) => setRainfallChange(Number(e.target.value))}
                  className="w-full border border-gray-300 rounded-lg px-3 py-2"
                  min="-100"
                  max="100"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Negative values simulate drought, positive simulate increased rainfall
                </p>
              </div>
            )}

            {scenarioType === 'INFRASTRUCTURE' && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Solar Pumps to Add
                </label>
                <input
                  type="number"
                  value={solarPumps}
                  onChange={(e) => setSolarPumps(Number(e.target.value))}
                  className="w-full border border-gray-300 rounded-lg px-3 py-2"
                  min="0"
                  max="100"
                />
              </div>
            )}

            {scenarioType === 'POLICY' && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Subsidy Amount ($)
                </label>
                <input
                  type="number"
                  value={subsidyAmount}
                  onChange={(e) => setSubsidyAmount(Number(e.target.value))}
                  className="w-full border border-gray-300 rounded-lg px-3 py-2"
                  min="0"
                  step="100"
                />
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
            >
              {loading ? 'Running Simulation...' : 'Run Simulation'}
            </button>
          </form>

          {error && (
            <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-3">
              <p className="text-red-800 text-sm">{error}</p>
            </div>
          )}
        </div>

        {/* Results */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Simulation Results</h3>
          
          {!result && !loading && (
            <div className="text-center text-gray-500 py-12">
              <p>Submit a scenario to see results</p>
            </div>
          )}

          {loading && (
            <div className="text-center text-gray-600 py-12">
              <div className="animate-pulse">Running AI simulation...</div>
            </div>
          )}

          {result && (result as any).predicted_metrics && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-blue-50 rounded-lg p-4">
                  <div className="text-xs font-medium text-blue-900">Water Stress</div>
                  <div className="text-2xl font-bold text-blue-600 mt-1">
                    {((result as any).predicted_metrics.water_stress * 100).toFixed(1)}%
                  </div>
                  <div className="text-xs text-gray-600 mt-1">
                    Change: {((result as any).deltas.water_stress * 100).toFixed(1)}%
                  </div>
                </div>

                <div className="bg-green-50 rounded-lg p-4">
                  <div className="text-xs font-medium text-green-900">Crop Yield</div>
                  <div className="text-2xl font-bold text-green-600 mt-1">
                    {(result as any).predicted_metrics.crop_yield.toFixed(0)}
                  </div>
                  <div className="text-xs text-gray-600 mt-1">
                    Change: {(result as any).deltas.crop_yield.toFixed(0)} kg/ha
                  </div>
                </div>

                <div className="bg-yellow-50 rounded-lg p-4">
                  <div className="text-xs font-medium text-yellow-900">Energy Cost</div>
                  <div className="text-2xl font-bold text-yellow-600 mt-1">
                    ${(result as any).predicted_metrics.energy_cost.toFixed(0)}
                  </div>
                  <div className="text-xs text-gray-600 mt-1">
                    Change: ${(result as any).deltas.energy_cost.toFixed(0)}
                  </div>
                </div>

                <div className="bg-purple-50 rounded-lg p-4">
                  <div className="text-xs font-medium text-purple-900">Income Stability</div>
                  <div className="text-2xl font-bold text-purple-600 mt-1">
                    {((result as any).predicted_metrics.income_stability * 100).toFixed(1)}%
                  </div>
                  <div className="text-xs text-gray-600 mt-1">
                    Change: {((result as any).deltas.income_stability * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              {(result as any).cascading_impacts && (result as any).cascading_impacts.length > 0 && (
                <div className="mt-4 pt-4 border-t">
                  <h4 className="font-medium text-gray-700 text-sm mb-2">Cascading Effects:</h4>
                  <div className="text-xs text-gray-600 space-y-2">
                    {(result as any).cascading_impacts.map((impact: any, idx: number) => (
                      <div key={idx} className="bg-gray-50 p-2 rounded">
                        <div className="font-medium">{impact.source_system} → {impact.target_system}</div>
                        <div className="text-gray-600">{impact.description}</div>
                        <div className="text-gray-500">Impact: {(impact.impact_magnitude * 100).toFixed(1)}%</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {(result as any).explanations && (
                <div className="mt-4 pt-4 border-t">
                  <h4 className="font-medium text-gray-700 text-sm mb-2">AI Explanations:</h4>
                  <div className="text-xs text-gray-600 space-y-1">
                    <div>💧 {(result as any).explanations.water}</div>
                    <div>🌾 {(result as any).explanations.crop}</div>
                    <div>⚡ {(result as any).explanations.energy}</div>
                    <div>💰 {(result as any).explanations.income}</div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Quick Test Scenarios */}
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="font-semibold mb-3">Quick Test Scenarios</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <button
            onClick={() => {
              setScenarioType('RAINFALL_CHANGE')
              setRainfallChange(-40)
            }}
            className="text-left p-3 bg-white rounded border hover:border-blue-500"
          >
            <div className="font-medium text-sm">Severe Drought</div>
            <div className="text-xs text-gray-600">-40% rainfall</div>
          </button>
          <button
            onClick={() => {
              setScenarioType('INFRASTRUCTURE')
              setSolarPumps(20)
            }}
            className="text-left p-3 bg-white rounded border hover:border-blue-500"
          >
            <div className="font-medium text-sm">Solar Upgrade</div>
            <div className="text-xs text-gray-600">Add 20 solar pumps</div>
          </button>
          <button
            onClick={() => {
              setScenarioType('POLICY')
              setSubsidyAmount(10000)
            }}
            className="text-left p-3 bg-white rounded border hover:border-blue-500"
          >
            <div className="font-medium text-sm">Large Subsidy</div>
            <div className="text-xs text-gray-600">$10,000 support</div>
          </button>
        </div>
      </div>
    </div>
  )
}
