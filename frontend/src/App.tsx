import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Timeline from './pages/Timeline'
import Planner from './pages/Planner'
import Knowledge from './pages/Knowledge'
import Financial from './pages/Financial'
import Health from './pages/Health'
import Goals from './pages/Goals'

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/timeline" element={<Timeline />} />
          <Route path="/planner" element={<Planner />} />
          <Route path="/knowledge" element={<Knowledge />} />
          <Route path="/financial" element={<Financial />} />
          <Route path="/health" element={<Health />} />
          <Route path="/goals" element={<Goals />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App
