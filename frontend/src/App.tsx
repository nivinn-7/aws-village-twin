import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Navigation from './components/Navigation'
import Dashboard from './pages/Dashboard'
import Scenarios from './pages/Scenarios'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-100">
        <header className="bg-blue-600 text-white p-6">
          <div className="container mx-auto">
            <h1 className="text-3xl font-bold">VillageTwin AI Digital Twin</h1>
            <p className="mt-2">Rural village modeling and scenario simulation</p>
          </div>
        </header>
        
        <Navigation />
        
        <main className="container mx-auto p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/scenarios" element={<Scenarios />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
