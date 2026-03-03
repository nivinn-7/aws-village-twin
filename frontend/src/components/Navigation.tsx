import React from 'react'
import { Link, useLocation } from 'react-router-dom'

export default function Navigation() {
  const location = useLocation()
  
  const isActive = (path: string) => location.pathname === path
  
  return (
    <nav className="bg-white shadow-sm">
      <div className="container mx-auto px-6">
        <div className="flex space-x-8">
          <Link
            to="/"
            className={`py-4 px-2 border-b-2 ${
              isActive('/') 
                ? 'border-blue-600 text-blue-600' 
                : 'border-transparent text-gray-600 hover:text-blue-600'
            }`}
          >
            Dashboard
          </Link>
          <Link
            to="/scenarios"
            className={`py-4 px-2 border-b-2 ${
              isActive('/scenarios') 
                ? 'border-blue-600 text-blue-600' 
                : 'border-transparent text-gray-600 hover:text-blue-600'
            }`}
          >
            Scenarios
          </Link>
        </div>
      </div>
    </nav>
  )
}
