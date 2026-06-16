import { useEffect, useState } from 'react'
import { getDemands, scoreDemand, getLeaderboard } from '../services/api'
import { StatusBadge, PriorityBadge, ActionBadge } from '../components/StatusBadge'
import DPIRadarChart from '../components/DPIRadarChart'
import toast from 'react-hot-toast'
import { BarChart3, Zap, RefreshCw, ArrowRight, TrendingUp, ChevronDown, ChevronUp } from 'lucide-react'

const DIMENSIONS = [
  { key: 'strategic_alignment', label: 'Strategic Alignment', weight: '25%', color: 'bg-blue-500', desc: 'Alignment with org strategy' },
  { key: 'financial_value', label: 'Financial Value / ROI', weight: '20%', color: 'bg-green-500', desc: 'Financial return & savings' },
  { key: 'risk_impact', label: 'Risk Impact', weight: '20%', color: 'bg-red-500', desc: 'Business risk if not done' },
  { key: 'urgency', label: 'Urgency', weight: '15%', color: 'bg-orange-500', desc: 'Time criticality' },
  { key: 'resource_feasibility', label: 'Resource Feasibility', weight: '10%', color: 'bg-purple-500', desc: 'Available capacity & skills' },
  { key: 'technical_feasibility', label: 'Technical Feasibility', weight: '10%', color: 'bg-cyan-500', desc: 'Technical complexity' },
]

function ScoreBar({ score, max = 10 }) {
  const pct = (score / max) * 100
  const color = pct >= 70 ? 'bg-green-500' : pct >= 40 ? 'bg-yellow-400' : 'bg-red-400'
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full transition-all duration-700`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs font-bold w-8 text-right">{score?.toFixed(1)}</span>
    </div>
  )
}

function DPIGauge({ score }) {
  const pct = score / 100
  const color = score >= 75 ? '#22c55e' : score >= 45 ? '#f59e0b' : '#ef4444'
  const category = score >= 75 ? 'Tier 1 — Priority' : score >= 45 ? 'Tier 2 — Standard' : 'Tier 3 — Deferred'
  return (
    <div className="flex flex-col items-center">
      <div className="relative w-32 h-32">
        <svg viewBox="0 0 120 120" className="w-full h-full -rotate-90">
          <circle cx="60" cy="60" r="50" fill="none" stroke="#f1f5f9" strokeWidth="12" />
          <circle cx="60" cy="60" r="50" fill="none" stroke={color} strokeWidth="12"
            strokeDasharray={`${pct * 314} 314`} strokeLinecap="round" className="transition-all duration-1000" />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-black text-ey-gray">{score?.toFixed(0)}</span>
          <span className="text-[10px] text-gray-400 font-medium">/100</span>
        </div>
      </div>
      <span className="text-xs font-semibold mt-1" style={{ color }}>{category}</span>
    </div>
  )
}

function DemandScoreCard({ demand, onScore, scoring }) {
  const [expanded, setExpanded] = useState(false)
  const score = demand.dpi_score

  return (
    <div className="border border-gray-100 rounded-xl overflow-hidden bg-white">
      <div className="flex items-start gap-4 p-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-mono text-xs font-semibold text-ey-gray bg-gray-100 px-2 py-0.5 rounded">{demand.demand_id}</span>
            <span className="text-sm font-medium text-ey-gray">{demand.title}</span>
          </div>
          <div className="flex items-center gap-2 mt-1.5 flex-wrap">
            <span className="text-xs text-gray-400">{demand.department}</span>
            <StatusBadge status={demand.status} />
            {demand.priority && <PriorityBadge priority={demand.priority} />}
            {score && <span className="text-xs font-bold text-white bg-ey-yellow px-2 py-0.5 rounded">DPI: {score.dpi_score?.toFixed(1)}</span>}
            {score?.suggested_action && <ActionBadge action={score.suggested_action} />}
          </div>
        </div>

        <div className="flex items-center gap-2 flex-shrink-0">
          <button
            onClick={() => onScore(demand.demand_id)}
            disabled={scoring === demand.demand_id}
            className="btn-primary text-xs py-2 px-3"
          >
            {scoring === demand.demand_id ? (
              <><RefreshCw size={12} className="animate-spin" /> Scoring...</>
            ) : score ? (
              <><RefreshCw size={12} /> Re-Score</>
            ) : (
              <><Zap size={12} /> Run DPI Agent</>
            )}
          </button>
          {score && (
            <button onClick={() => setExpanded(!expanded)} className="btn-ghost text-xs py-2 px-3">
              {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            </button>
          )}
        </div>
      </div>

      {expanded && score && (
        <div className="border-t border-gray-100 bg-gray-50 p-5">
          <div className="grid grid-cols-2 gap-6">
            {/* Radar Chart */}
            <div>
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-3">DPI Dimension Spider Chart</p>
              <DPIRadarChart score={score} />
              <div className="mt-2 text-center">
                <DPIGauge score={score.dpi_score} />
              </div>
            </div>

            {/* Dimension breakdown */}
            <div className="space-y-3">
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Dimension Scores</p>
              {DIMENSIONS.map(dim => (
                <div key={dim.key}>
                  <div className="flex items-center justify-between mb-1">
                    <div className="flex items-center gap-2">
                      <span className={`w-2 h-2 rounded-full ${dim.color}`} />
                      <span className="text-xs font-medium text-ey-gray">{dim.label}</span>
                      <span className="text-[10px] text-gray-400">{dim.weight}</span>
                    </div>
                  </div>
                  <ScoreBar score={score[dim.key]} />
                  {score[`${dim.key}_rationale`] && (
                    <p className="text-[11px] text-gray-500 mt-1 pl-4 leading-relaxed">{score[`${dim.key}_rationale`]}</p>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Summary & Action */}
          {score.agent_summary && (
            <div className="mt-4 bg-ey-gray text-white rounded-lg p-4">
              <p className="text-xs font-semibold text-ey-yellow mb-1">AI Agent Summary</p>
              <p className="text-sm leading-relaxed">{score.agent_summary}</p>
            </div>
          )}
          {score.suggested_action_rationale && (
            <div className="mt-3 flex items-start gap-3 bg-white border border-gray-200 rounded-lg p-3">
              <ActionBadge action={score.suggested_action} />
              <p className="text-sm text-gray-700">{score.suggested_action_rationale}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function DPIScoring() {
  const [demands, setDemands] = useState([])
  const [leaderboard, setLeaderboard] = useState([])
  const [loading, setLoading] = useState(true)
  const [scoring, setScoring] = useState(null)
  const [view, setView] = useState('score')

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [demandsRes, lbRes] = await Promise.all([
        getDemands({ limit: 50 }),
        getLeaderboard()
      ])
      const eligible = demandsRes.data.filter(d => !['New', 'Duplicate'].includes(d.status))
      setDemands(eligible)
      setLeaderboard(lbRes.data)
    } catch (err) {
      toast.error('Failed to load data.')
    } finally {
      setLoading(false)
    }
  }

  const handleScore = async (demandId) => {
    setScoring(demandId)
    try {
      await scoreDemand(demandId)
      toast.success(`DPI scoring complete for ${demandId}`)
      await fetchData()
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Scoring failed.')
    } finally {
      setScoring(null)
    }
  }

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 text-xs text-ey-gray-mid mb-2">
          <span className="w-5 h-5 rounded-full bg-ey-yellow text-white font-bold text-[10px] flex items-center justify-center">03</span>
          Use Case 2 · DPI Scoring AI Agent
        </div>
        <h1 className="text-2xl font-bold text-ey-gray">Demand Prioritization Index (DPI)</h1>
        <p className="text-sm text-ey-gray-mid mt-1">
          AI agent scores each demand on 6 weighted dimensions to produce an objective prioritization score.
        </p>
      </div>

      {/* DPI Dimensions Info */}
      <div className="card p-4">
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-3">The 6 DPI Scoring Dimensions</p>
        <div className="grid grid-cols-3 gap-3">
          {DIMENSIONS.map(dim => (
            <div key={dim.key} className="flex items-center gap-3 p-2.5 bg-gray-50 rounded-lg">
              <span className={`w-2.5 h-2.5 rounded-full flex-shrink-0 ${dim.color}`} />
              <div>
                <p className="text-xs font-semibold text-ey-gray">{dim.label}</p>
                <p className="text-[10px] text-gray-400">{dim.desc} · Weight: <strong>{dim.weight}</strong></p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* View toggle */}
      <div className="flex items-center gap-2">
        {[
          { key: 'score', label: 'Score Demands' },
          { key: 'leaderboard', label: '🏆 DPI Leaderboard' },
        ].map(v => (
          <button key={v.key} onClick={() => setView(v.key)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              view === v.key ? 'bg-ey-gray text-white' : 'bg-white text-gray-500 border border-gray-200 hover:bg-gray-50'
            }`}>
            {v.label}
          </button>
        ))}
        <button onClick={fetchData} className="ml-auto btn-ghost text-xs">
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <div className="w-8 h-8 border-4 border-ey-yellow border-t-transparent rounded-full animate-spin" />
        </div>
      ) : view === 'score' ? (
        <div className="space-y-3">
          {demands.length === 0 ? (
            <div className="card p-12 text-center">
              <BarChart3 size={40} className="text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500 font-medium">No demands ready for scoring.</p>
              <p className="text-sm text-gray-400">Run deduplication first to move demands to 'Under Review'.</p>
            </div>
          ) : (
            demands.map(d => (
              <DemandScoreCard key={d.id} demand={d} onScore={handleScore} scoring={scoring} />
            ))
          )}
        </div>
      ) : (
        /* Leaderboard View */
        <div className="card overflow-hidden">
          <div className="card-header">
            <h3 className="font-semibold text-ey-gray">DPI Leaderboard — Top Prioritized Demands</h3>
          </div>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase w-10">#</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase">Demand</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase">Department</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase">DPI Score</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase">Category</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase">Action</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-400 uppercase">Priority</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {leaderboard.map((row, i) => (
                <tr key={row.demand_id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-bold text-gray-300">{i + 1}</td>
                  <td className="px-4 py-3">
                    <span className="font-mono text-xs bg-gray-100 px-1.5 py-0.5 rounded mr-2">{row.demand_id}</span>
                    <span className="text-sm text-ey-gray line-clamp-1">{row.title}</span>
                  </td>
                  <td className="px-4 py-3 text-xs text-gray-500">{row.department}</td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div className="w-16 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                        <div className="h-full bg-ey-yellow rounded-full" style={{ width: `${row.dpi_score}%` }} />
                      </div>
                      <span className="font-bold text-sm">{row.dpi_score?.toFixed(1)}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-xs text-gray-600">{row.dpi_category}</td>
                  <td className="px-4 py-3"><ActionBadge action={row.suggested_action} /></td>
                  <td className="px-4 py-3"><PriorityBadge priority={row.priority} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Next step */}
      <div className="card p-4 bg-ey-yellow/10 border border-ey-yellow/30 flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold text-ey-gray">Ready for BRD Generation?</p>
          <p className="text-xs text-gray-500">Generate Business Requirement Documents for scored demands.</p>
        </div>
        <a href="/brd" className="btn-secondary text-sm">
          Go to BRD Generator <ArrowRight size={14} />
        </a>
      </div>
    </div>
  )
}
