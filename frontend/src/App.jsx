import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import DemandIntake from './pages/DemandIntake'
import Deduplication from './pages/Deduplication'
import DPIScoring from './pages/DPIScoring'
import BRDGenerator from './pages/BRDGenerator'
import DemandDetail from './pages/DemandDetail'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="intake" element={<DemandIntake />} />
          <Route path="deduplication" element={<Deduplication />} />
          <Route path="scoring" element={<DPIScoring />} />
          <Route path="brd" element={<BRDGenerator />} />
          <Route path="demands/:demandId" element={<DemandDetail />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
