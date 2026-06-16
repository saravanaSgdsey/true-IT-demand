import { useEffect, useState } from 'react'
import { getDemands, runDeduplication, getDedupResult } from '../services/api'
import { StatusBadge } from '../components/StatusBadge'
import toast from 'react-hot-toast'
import { GitMerge, Search, CheckCircle, AlertTriangle, Copy, ArrowRight, RefreshCw } from 'lucide-react'

function SimilarityBar({ score }) {
  const pct = Math.round(score * 100)
  const color = pct >= 85 ? 'bg-red-500' : pct >= 70 ? 'bg-orange-400' : pct >= 50 ? 'bg-yellow-400' : 'bg-green-400'
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-1.5 bg-gray-100 rounded-full overflow-hidden">
        <div className={`h-full ${color} transition-all duration-500`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs font-mono font-medium w-10 text-right">{pct}%</span>
    </div>
  )
}

function DemandRow({ demand, onRun, running }) {
  const [result, setResult] = useState(demand.dedup_result || null)
  const [expanded, setExpanded] = useState(false)

  const handleRun = async () => {
    try {
      const res = await onRun(demand.demand_id)
      setResult(res)
      setExpanded(true)
    } catch (err) {
      // handled in parent
    }
  }

  return (
    <div className="border border-gray-100 rounded-xl overflow-hidden">
      <div className="flex items-start gap-4 p-4 bg-white">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-mono text-xs font-semibold text-ey-gray bg-gray-100 px-2 py-0.5 rounded">{demand.demand_id}</span>
            <span className="text-sm font-medium text-ey-gray truncate">{demand.title}</span>
          </div>
          <div className="flex items-center gap-3 mt-1.5">
            <span className="text-xs text-gray-400">{demand.department}</span>
            <span className="text-xs text-gray-300">·</span>
            <span className="text-xs text-gray-400">{demand.requestor_name}</span>
            <span className="text-xs text-gray-300">·</span>
            <StatusBadge status={demand.status} />
          </div>
        </div>

        <div className="flex items-center gap-2 flex-shrink-0">
          {result && (
            <div className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium ${result.is_duplicate ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'}`}>
              {result.is_duplicate ? <Copy size={12} /> : <CheckCircle size={12} />}
              {result.is_duplicate ? 'Duplicate' : 'Unique'}
            </div>
          )}
          <button
            onClick={handleRun}
            disabled={running === demand.demand_id}
            className="btn-primary text-xs py-2 px-3"
          >
            {running === demand.demand_id ? (
              <><RefreshCw size={12} className="animate-spin" /> Analyzing...</>
            ) : result ? (
              <><RefreshCw size={12} /> Re-Run</>
            ) : (
              <><Search size={12} /> Run Agent</>
            )}
          </button>
          {result && (
            <button onClick={() => setExpanded(!expanded)} className="btn-ghost text-xs py-2 px-3">
              {expanded ? '▲ Hide' : '▼ Show'} Analysis
            </button>
          )}
        </div>
      </div>

      {/* Expanded Result */}
      {expanded && result && (
        <div className="border-t border-gray-100 bg-gray-50 p-4 space-y-4">
          {/* Status */}
          <div className={`flex items-start gap-3 p-3 rounded-lg ${result.is_duplicate ? 'bg-red-50 border border-red-200' : 'bg-green-50 border border-green-200'}`}>
            {result.is_duplicate ? (
              <AlertTriangle size={18} className="text-red-500 flex-shrink-0 mt-0.5" />
            ) : (
              <CheckCircle size={18} className="text-green-500 flex-shrink-0 mt-0.5" />
            )}
            <div>
              <p className={`text-sm font-semibold ${result.is_duplicate ? 'text-red-800' : 'text-green-800'}`}>
                {result.is_duplicate ? `Duplicate of ${result.duplicate_of_demand_id}` : 'Unique Demand — Proceed to DPI Scoring'}
              </p>
              {result.duplicate_reason && (
                <p className="text-xs text-red-700 mt-0.5">{result.duplicate_reason}</p>
              )}
            </div>
          </div>

          {/* Agent Analysis */}
          <div>
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">AI Agent Analysis</p>
            <div className="bg-white border border-gray-200 rounded-lg p-3">
              <p className="text-sm text-gray-700 leading-relaxed">{result.agent_analysis}</p>
            </div>
          </div>

          {/* Similar Demands */}
          {result.similar_demands && result.similar_demands.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Top Similar Demands</p>
              <div className="space-y-2">
                {result.similar_demands.map((sd, i) => (
                  <div key={i} className="bg-white border border-gray-200 rounded-lg p-3">
                    <div className="flex items-center justify-between mb-1.5">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs bg-gray-100 px-1.5 py-0.5 rounded">{sd.demand_id}</span>
                        <span className="text-sm text-ey-gray font-medium">{sd.title}</span>
                      </div>
                      <StatusBadge status={sd.status} />
                    </div>
                    <SimilarityBar score={sd.similarity_score} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function Deduplication() {
  const [demands, setDemands] = useState([])
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(null)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    fetchDemands()
  }, [])

  const fetchDemands = async () => {
    setLoading(true)
    try {
      const res = await getDemands({ limit: 50 })
      setDemands(res.data)
    } catch (err) {
      toast.error('Failed to load demands.')
    } finally {
      setLoading(false)
    }
  }

  const handleRun = async (demandId) => {
    setRunning(demandId)
    try {
      const res = await runDeduplication(demandId)
      toast.success(`Deduplication analysis complete for ${demandId}`)
      await fetchDemands()
      return res.data
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Deduplication failed.')
      throw err
    } finally {
      setRunning(null)
    }
  }

  const filtered = demands.filter(d => {
    if (filter === 'all') return true
    if (filter === 'new') return d.status === 'New'
    if (filter === 'duplicate') return d.status === 'Duplicate'
    if (filter === 'unique') return d.status === 'Under Review'
    return true
  })

  const newCount = demands.filter(d => d.status === 'New').length
  const dupCount = demands.filter(d => d.status === 'Duplicate').length
  const uniqueCount = demands.filter(d => d.status === 'Under Review').length

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 text-xs text-ey-gray-mid mb-2">
          <span className="w-5 h-5 rounded-full bg-ey-yellow text-white font-bold text-[10px] flex items-center justify-center">02</span>
          Use Case 1 · De-Duplication AI Agent
        </div>
        <h1 className="text-2xl font-bold text-ey-gray">Demand De-Duplication</h1>
        <p className="text-sm text-ey-gray-mid mt-1">
          AI agent analyzes semantic similarity and business context to identify duplicate demands.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: 'Total Demands', value: demands.length, color: 'text-ey-gray' },
          { label: 'Pending Analysis', value: newCount, color: 'text-blue-600' },
          { label: 'Duplicates Found', value: dupCount, color: 'text-orange-500' },
          { label: 'Unique Demands', value: uniqueCount, color: 'text-green-600' },
        ].map(s => (
          <div key={s.label} className="card p-4 text-center">
            <p className={`text-3xl font-bold ${s.color}`}>{s.value}</p>
            <p className="text-xs text-gray-500 mt-1">{s.label}</p>
          </div>
        ))}
      </div>

      {/* How it works */}
      <div className="card p-4 bg-ey-gray text-white">
        <div className="flex items-start gap-4">
          <div className="w-8 h-8 rounded-lg bg-ey-yellow flex items-center justify-center flex-shrink-0">
            <GitMerge size={16} className="text-white" />
          </div>
          <div>
            <p className="text-sm font-semibold">How the De-Duplication AI Agent Works</p>
            <div className="flex items-center gap-6 mt-2 text-white/70 text-xs">
              {[
                '1. Generate semantic embedding for new demand',
                '2. Compute cosine similarity with all existing demands',
                '3. LLM deep analysis on top candidates',
                '4. Flag duplicates or proceed to scoring',
              ].map((s, i) => (
                <span key={i} className="flex items-center gap-1.5">
                  <span className="w-4 h-4 rounded-full bg-white/10 text-[9px] flex items-center justify-center">{i + 1}</span>
                  {s.slice(3)}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Filter tabs */}
      <div className="flex items-center gap-2">
        {[
          { key: 'all', label: `All (${demands.length})` },
          { key: 'new', label: `Pending (${newCount})` },
          { key: 'duplicate', label: `Duplicates (${dupCount})` },
          { key: 'unique', label: `Unique (${uniqueCount})` },
        ].map(f => (
          <button
            key={f.key}
            onClick={() => setFilter(f.key)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              filter === f.key ? 'bg-ey-gray text-white' : 'bg-white text-gray-500 hover:bg-gray-50 border border-gray-200'
            }`}
          >
            {f.label}
          </button>
        ))}
        <button onClick={fetchDemands} className="ml-auto btn-ghost text-xs">
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {/* Demand list */}
      {loading ? (
        <div className="flex items-center justify-center py-12">
          <div className="w-8 h-8 border-4 border-ey-yellow border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.length === 0 ? (
            <div className="card p-12 text-center">
              <GitMerge size={40} className="text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500 font-medium">No demands found for this filter.</p>
            </div>
          ) : (
            filtered.map(d => (
              <DemandRow key={d.id} demand={d} onRun={handleRun} running={running} />
            ))
          )}
        </div>
      )}

      {/* Next step CTA */}
      <div className="card p-4 bg-ey-yellow/10 border border-ey-yellow/30 flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold text-ey-gray">Ready for DPI Scoring?</p>
          <p className="text-xs text-gray-500">{uniqueCount} unique demands are ready for prioritization scoring.</p>
        </div>
        <a href="/scoring" className="btn-secondary text-sm">
          Go to DPI Scoring <ArrowRight size={14} />
        </a>
      </div>
    </div>
  )
}
