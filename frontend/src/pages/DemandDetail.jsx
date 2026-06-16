import { useEffect, useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { getDemand, runDeduplication, scoreDemand, generateBRD } from '../services/api'
import { StatusBadge, PriorityBadge, ActionBadge } from '../components/StatusBadge'
import DPIRadarChart from '../components/DPIRadarChart'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'
import { ArrowLeft, Zap, GitMerge, FileText, RefreshCw } from 'lucide-react'

export default function DemandDetail() {
  const { demandId } = useParams()
  const navigate = useNavigate()
  const [demand, setDemand] = useState(null)
  const [loading, setLoading] = useState(true)
  const [working, setWorking] = useState(null)

  const fetchDemand = async () => {
    try {
      const res = await getDemand(demandId)
      setDemand(res.data)
    } catch (err) {
      toast.error('Demand not found.')
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchDemand() }, [demandId])

  const runAction = async (action, fn) => {
    setWorking(action)
    try {
      await fn(demandId)
      toast.success(`${action} completed!`)
      await fetchDemand()
    } catch (err) {
      toast.error(err.response?.data?.detail || `${action} failed.`)
    } finally {
      setWorking(null)
    }
  }

  if (loading) return (
    <div className="p-8 flex items-center justify-center h-full">
      <div className="w-8 h-8 border-4 border-ey-yellow border-t-transparent rounded-full animate-spin" />
    </div>
  )

  const d = demand
  const score = d.dpi_score
  const brd = d.brd

  return (
    <div className="p-8 max-w-5xl mx-auto space-y-6">
      {/* Back */}
      <button onClick={() => navigate(-1)} className="flex items-center gap-2 text-sm text-gray-500 hover:text-ey-gray transition-colors">
        <ArrowLeft size={16} /> Back
      </button>

      {/* Header */}
      <div className="card p-6">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1">
            <div className="flex items-center gap-2 flex-wrap mb-2">
              <span className="font-mono text-sm font-bold bg-ey-gray text-ey-yellow px-2.5 py-1 rounded">{d.demand_id}</span>
              <StatusBadge status={d.status} />
              {d.priority && <PriorityBadge priority={d.priority} />}
            </div>
            <h1 className="text-xl font-bold text-ey-gray">{d.title}</h1>
            <div className="flex flex-wrap gap-4 mt-2 text-sm text-gray-500">
              <span>📁 {d.department}{d.business_unit ? ` · ${d.business_unit}` : ''}</span>
              <span>👤 {d.requestor_name}</span>
              {d.project_type && <span>🏷️ {d.project_type}</span>}
              {d.submitted_at && <span>📅 {new Date(d.submitted_at).toLocaleDateString()}</span>}
            </div>
          </div>

          {/* Actions */}
          <div className="flex flex-col gap-2">
            {d.status === 'New' && (
              <button onClick={() => runAction('Deduplication', runDeduplication)} disabled={working}
                className="btn-secondary text-xs">
                {working === 'Deduplication' ? <RefreshCw size={12} className="animate-spin" /> : <GitMerge size={12} />}
                Run Dedup Agent
              </button>
            )}
            {['Under Review', 'Scored'].includes(d.status) && !score && (
              <button onClick={() => runAction('DPI Scoring', scoreDemand)} disabled={working}
                className="btn-primary text-xs">
                {working === 'DPI Scoring' ? <RefreshCw size={12} className="animate-spin" /> : <Zap size={12} />}
                Run DPI Agent
              </button>
            )}
            {d.status === 'Scored' && !brd && (
              <button onClick={() => runAction('BRD Generation', generateBRD)} disabled={working}
                className="btn-primary text-xs">
                {working === 'BRD Generation' ? <RefreshCw size={12} className="animate-spin" /> : <FileText size={12} />}
                Generate BRD
              </button>
            )}
          </div>
        </div>

        {/* Details */}
        <div className="grid grid-cols-2 gap-6 mt-4 pt-4 border-t border-gray-100">
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase mb-1">Description</p>
            <p className="text-sm text-gray-700 leading-relaxed">{d.description}</p>
          </div>
          <div className="space-y-3">
            {d.business_problem && (
              <div>
                <p className="text-xs font-semibold text-gray-400 uppercase mb-1">Business Problem</p>
                <p className="text-sm text-gray-700 leading-relaxed">{d.business_problem}</p>
              </div>
            )}
            {d.expected_outcome && (
              <div>
                <p className="text-xs font-semibold text-gray-400 uppercase mb-1">Expected Outcome</p>
                <p className="text-sm text-gray-700 leading-relaxed">{d.expected_outcome}</p>
              </div>
            )}
          </div>
        </div>

        {/* Financials */}
        <div className="flex gap-6 mt-4 pt-4 border-t border-gray-100">
          {d.estimated_budget && <div><p className="text-xs text-gray-400">Budget</p><p className="font-semibold">${d.estimated_budget.toLocaleString()}</p></div>}
          {d.estimated_effort_days && <div><p className="text-xs text-gray-400">Effort</p><p className="font-semibold">{d.estimated_effort_days} days</p></div>}
          {d.affected_users && <div><p className="text-xs text-gray-400">Users</p><p className="font-semibold">{d.affected_users.toLocaleString()}</p></div>}
        </div>
      </div>

      {/* DPI Score */}
      {score && (
        <div className="card">
          <div className="card-header flex items-center gap-2">
            <Zap size={16} className="text-ey-yellow" />
            <h2 className="font-semibold text-ey-gray">DPI Score Results</h2>
            <span className="ml-auto font-bold text-lg">{score.dpi_score?.toFixed(1)}/100</span>
            <ActionBadge action={score.suggested_action} />
          </div>
          <div className="card-body">
            <div className="grid grid-cols-2 gap-6">
              <DPIRadarChart score={score} />
              <div className="space-y-2">
                {[
                  { key: 'strategic_alignment', label: 'Strategic Alignment' },
                  { key: 'financial_value', label: 'Financial Value' },
                  { key: 'risk_impact', label: 'Risk Impact' },
                  { key: 'urgency', label: 'Urgency' },
                  { key: 'resource_feasibility', label: 'Resource Feasibility' },
                  { key: 'technical_feasibility', label: 'Technical Feasibility' },
                ].map(dim => (
                  <div key={dim.key} className="flex items-center gap-3">
                    <span className="text-xs text-gray-600 w-36 flex-shrink-0">{dim.label}</span>
                    <div className="flex-1 h-1.5 bg-gray-100 rounded-full">
                      <div className="h-full bg-ey-yellow rounded-full" style={{ width: `${(score[dim.key] / 10) * 100}%` }} />
                    </div>
                    <span className="text-xs font-bold w-8 text-right">{score[dim.key]?.toFixed(1)}</span>
                  </div>
                ))}
                {score.agent_summary && (
                  <div className="mt-3 bg-gray-50 rounded-lg p-3">
                    <p className="text-xs text-gray-700 leading-relaxed">{score.agent_summary}</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* BRD */}
      {brd && (
        <div className="card">
          <div className="card-header flex items-center gap-2">
            <FileText size={16} className="text-indigo-500" />
            <h2 className="font-semibold text-ey-gray">BRD: {brd.brd_id}</h2>
            <StatusBadge status={brd.status} />
            <Link to="/brd" className="ml-auto btn-ghost text-xs">Open in BRD Generator →</Link>
          </div>
          <div className="card-body prose max-w-none">
            {brd.executive_summary && <ReactMarkdown>{brd.executive_summary}</ReactMarkdown>}
          </div>
        </div>
      )}
    </div>
  )
}
