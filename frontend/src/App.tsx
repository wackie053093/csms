import React from 'react'
import { HelmetAsync } from 'react-helmet-async'

const App: React.FC = () => {
  return (
    <HelmetAsync>
      <div className="app">
        <h1>CSMS - College Schedule Management System</h1>
      </div>
    </HelmetAsync>
  )
}

export default App
