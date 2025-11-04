import { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import './App.css'

function Dashboard() {
  return (
    <div>
      <h1>Dashboard</h1>
      <p>Device statuses and list of detections will appear here.</p>
    </div>
  )
}

function DeviceView() {
  return (
    <div>
      <h1>Device View</h1>
      <p>Live snapshots from edge devices will appear here.</p>
    </div>
  )
}

function RoleSelection() {
  const [numDevices, setNumDevices] = useState(2)

  const handleNumDevicesChange = (event) => {
    setNumDevices(parseInt(event.target.value))
  }

  return (
    <div>
      <h1>Role Selection</h1>
      <p>Choose the number of devices for your setup:</p>
      <select value={numDevices} onChange={handleNumDevicesChange}>
        <option value={2}>2 Laptops (Edge + Fog/Cloud)</option>
        <option value={3}>3 Laptops (Edge + Fog + Cloud)</option>
      </select>

      {numDevices === 2 && (
        <div>
          <h2>2-Laptop Setup</h2>
          <p>Mark which laptop will be Edge and which will be combined Fog+Cloud, or allow auto-detection.</p>
          {/* Add UI for manual assignment or auto-detection trigger */}
        </div>
      )}

      {numDevices === 3 && (
        <div>
          <h2>3-Laptop Setup</h2>
          <p>Roles will be assigned as Edge, Fog, and Cloud based on discovery.</p>
          {/* Add UI for manual assignment or auto-detection trigger */}
        </div>
      )}

      <p>Manual role override options will be available here.</p>
    </div>
  )
}

function App() {
  return (
    <Router>
      <nav>
        <ul>
          <li>
            <Link to="/">Dashboard</Link>
          </li>
          <li>
            <Link to="/device-view">Device View</Link>
          </li>
          <li>
            <Link to="/role-selection">Role Selection</Link>
          </li>
        </ul>
      </nav>

      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/device-view" element={<DeviceView />} />
        <Route path="/role-selection" element={<RoleSelection />} />
      </Routes>
    </Router>
  )
}

export default App
