import React, { useEffect, useState } from 'react'
import axios from 'axios'

interface VillageStatus {
  timestamp: string
  water_status?: any
  crop_status?: any
  energy_status?: any
  income_status?: any
  overall_health_score?: number
}

export default function Dashboard() {
  const [status, setStatus] = useState<VillageStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchStatus()
  }, [])

  const fetchStatus = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/village/status?village_id=default')
      setStatus(response.data)
      setError('')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch village status')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-gray-600">Loading village data...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-800">Village Dashboard</h2>
        <p className="text-gray-600 mt-1">Real-time overview of village systems</p>
      </div>

      {error && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <p className="text-yellow-800">{error}</p>
          <p className="text-sm text-yellow-600 mt-2">
            Make sure the backend is running and you've ingested some data.
          </p>
        </div>
      )}

      {status && (
        <>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">Village Status</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {status.overall_health_score !== undefined && (
                <div className="bg-green-50 rounded p-4">
                  <div className="text-sm text-green-600 font-medium">Overall Health Score</div>
                  <div className="text-2xl font-bold text-green-900 mt-1">
                    {(status.overall_health_score * 100).toFixed(1)}%
                  </div>
                </div>
              )}
              <div className="bg-blue-50 rounded p-4">
                <div className="text-sm text-blue-600 font-medium">Last Updated</div>
                <div className="text-sm font-bold text-blue-900 mt-1">
                  {new Date(status.timestamp).toLocaleString()}
                </div>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-6">
              <h4 className="font-semibold text-blue-600 mb-2">💧 Water Systems</h4>
              {status.water_status ? (
                <div className="mt-3 space-y-1">
                  <div className="text-sm">
                    <span className="text-gray-600">Groundwater:</span>
                    <span className="font-medium ml-2">{status.water_status.groundwater_level?.toFixed(1)}m</span>
                  </div>
                  <div className="text-sm">
                    <span className="text-gray-600">Rainfall:</span>
                    <span className="font-medium ml-2">{status.water_status.rainfall?.toFixed(1)}mm</span>
                  </div>
                  <div className="text-sm">
                    <span className="text-gray-600">Irrigation:</span>
                    <span className="font-medium ml-2">{status.water_status.irrigation_volume?.toFixed(0)}L</span>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-600">No data yet</p>
              )}
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <h4 className="font-semibold text-green-600 mb-2">🌾 Crop Yields</h4>
              {status.crop_status ? (
                <div className="mt-3 space-y-1">
                  <div className="text-sm">
                    <span className="text-gray-600">Yield:</span>
                    <span className="font-medium ml-2">{status.crop_status.yield?.toFixed(0)} kg/ha</span>
                  </div>
                  <div className="text-sm">
                    <span className="text-gray-600">Soil Quality:</span>
                    <span className="font-medium ml-2">{(status.crop_status.soil_quality * 100)?.toFixed(0)}%</span>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-600">No data yet</p>
              )}
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <h4 className="font-semibold text-yellow-600 mb-2">⚡ Energy</h4>
              {status.energy_status ? (
                <div className="mt-3 space-y-1">
                  <div className="text-sm">
                    <span className="text-gray-600">Demand:</span>
                    <span className="font-medium ml-2">{status.energy_status.demand_kwh?.toFixed(1)} kWh</span>
                  </div>
                  <div className="text-sm">
                    <span className="text-gray-600">Cost:</span>
                    <span className="font-medium ml-2">${status.energy_status.cost?.toFixed(2)}</span>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-600">No data yet</p>
              )}
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <h4 className="font-semibold text-purple-600 mb-2">💰 Income</h4>
              {status.income_status ? (
                <div className="mt-3 space-y-1">
                  <div className="text-sm">
                    <span className="text-gray-600">Income:</span>
                    <span className="font-medium ml-2">${status.income_status.income?.toFixed(0)}</span>
                  </div>
                  <div className="text-sm">
                    <span className="text-gray-600">Expenses:</span>
                    <span className="font-medium ml-2">${status.income_status.expenses?.toFixed(0)}</span>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-600">No data yet</p>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
