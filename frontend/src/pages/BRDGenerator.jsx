import { useEffect, useState } from 'react'
import { getDemands, generateBRD, getBRD, updateBRDStatus } from '../services/api'
import { StatusBadge, PriorityBadge, ActionBadge } from '../components/StatusBadge'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { FileText, Zap, RefreshCw, Download, CheckCircle, Clock, ChevronDown, ChevronUp, X } from 'lucide-react'

const markdownComponents = {
  table: ({ children }) => (
    <div className="overflow-x-auto my-4">
      <table className="min-w-full border border-gray-200 rounded-lg text-sm">{children}</table>
    </div>
  ),
  thead: ({ children }) => (
    <thead className="bg-ey-gray text-white">{children}</thead>
  ),
  tbody: ({ children }) => (
    <tbody className="divide-y divide-gray-100">{children}</tbody>
  ),
  tr: ({ children }) => (
    <tr className="even:bg-gray-50">{children}</tr>
  ),
  th: ({ children }) => (
    <th className="px-4 py-2.5 text-left text-xs font-semibold uppercase tracking-wide whitespace-nowrap">{children}</th>
  ),
  td: ({ children }) => (
    <td className="px-4 py-2.5 text-gray-700 align-top">{children}</td>
  ),
}

const BRD_SECTIONS = [
  { key: 'executive_summary', label: 'Executive Summary' },
  { key: 'business_objectives', label: 'Business Objectives' },
  { key: 'project_scope', label: 'Project Scope' },
  { key: 'out_of_scope', label: 'Out of Scope' },
  { key: 'stakeholders', label: 'Stakeholders' },
  { key: 'functional_requirements', label: 'Functional Requirements' },
  { key: 'non_functional_requirements', label: 'Non-Functional Requirements' },
  { key: 'business_rules', label: 'Business Rules' },
  { key: 'assumptions_constraints', label: 'Assumptions & Constraints' },
  { key: 'risks_mitigation', label: 'Risks & Mitigation' },
  { key: 'success_metrics', label: 'Success Metrics & KPIs' },
  { key: 'implementation_timeline', label: 'Implementation Timeline' },
  { key: 'budget_estimate', label: 'Budget Estimate' },
  { key: 'approvals', label: 'Approvals & Sign-off' },
]

function BRDModal({ demand, brd, onClose, onStatusChange }) {
  const [activeSection, setActiveSection] = useState('executive_summary')
  const [updating, setUpdating] = useState(false)

  const handleStatusChange = async (status) => {
    setUpdating(true)
    try {
      await updateBRDStatus(brd.brd_id, status)
      toast.success(`BRD status updated to ${status}`)
      onStatusChange()
    } catch (err) {
      toast.error('Failed to update status.')
    } finally {
      setUpdating(false)
    }
  }

  const handleDownload = () => {
    let content = `# Business Requirements Document\n\n`
    content += `**BRD ID:** ${brd.brd_id}\n`
    content += `**Demand:** ${demand.demand_id} — ${demand.title}\n`
    content += `**Department:** ${demand.department}\n`
    content += `**Version:** ${brd.version}\n`
    content += `**Status:** ${brd.status}\n`
    content += `**Generated:** ${new Date(brd.generated_at).toLocaleDateString()}\n\n`
    content += '---\n\n'
    BRD_SECTIONS.forEach(s => {
      if (brd[s.key]) content += `${brd[s.key]}\n\n`
    })
    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${brd.brd_id}-${demand.demand_id}.md`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-6xl h-[90vh] flex flex-col overflow-hidden">
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100 bg-ey-gray text-white">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-ey-yellow flex items-center justify-center">
              <FileText size={16} className="text-white" />
            </div>
            <div>
              <p className="font-bold text-sm">{brd.brd_id} · {demand.title}</p>
              <p className="text-white/50 text-xs">{demand.demand_id} · {demand.department} · v{brd.version}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {['Draft', 'Under Review', 'Approved', 'Rejected'].map(s => (
              <button
                key={s}
                onClick={() => handleStatusChange(s)}
                disabled={updating || brd.status === s}
                className={`px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                  brd.status === s ? 'bg-ey-yellow text-white' : 'bg-white/10 text-white hover:bg-white/20'
                }`}
              >
                {s}
              </button>
            ))}
            <button onClick={handleDownload} className="btn-primary text-xs py-1.5 px-3 ml-2">
              <Download size={12} /> Export
            </button>
            <button onClick={onClose} className="w-8 h-8 rounded-lg bg-white/10 hover:bg-white/20 flex items-center justify-center transition-colors ml-1">
              <X size={16} />
            </button>
          </div>
        </div>

        <div className="flex flex-1 overflow-hidden">
          {/* Sidebar navigation */}
          <div className="w-48 flex-shrink-0 border-r border-gray-100 overflow-y-auto py-3">
            {BRD_SECTIONS.map(s => (
              <button
                key={s.key}
                onClick={() => setActiveSection(s.key)}
                className={`w-full text-left px-4 py-2 text-xs font-medium transition-colors ${
                  activeSection === s.key ? 'bg-ey-yellow text-white font-semibold' : 'text-gray-500 hover:bg-gray-50 hover:text-ey-gray'
                }`}
              >
                {s.label}
              </button>
            ))}
          </div>

          {/* Content */}
          <div className="flex-1 overflow-y-auto p-6">
            {BRD_SECTIONS.map(s => (
              activeSection === s.key && brd[s.key] ? (
                <div key={s.key} className="prose max-w-none">
                  <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>{brd[s.key]}</ReactMarkdown>
                </div>
              ) : activeSection === s.key ? (
                <div key={s.key} className="flex items-center justify-center h-32 text-gray-400">
                  <p className="text-sm">No content for this section.</p>
                </div>
              ) : null
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function DemandBRDCard({ demand, onGenerate, generating }) {
  const [showBRD, setShowBRD] = useState(false)
  const [brdData, setBrdData] = useState(demand.brd || null)
  const score = demand.dpi_score

  const handleGenerate = async () => {
    try {
      const res = await onGenerate(demand.demand_id)
      setBrdData(res)
      setShowBRD(true)
    } catch (err) {
      // handled in parent
    }
  }

  const handleView = () => {
    if (demand.brd) setBrdData(demand.brd)
    setShowBRD(true)
  }

  return (
    <>
      <div className="card p-4">
        <div className="flex items-start gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-mono text-xs font-semibold text-ey-gray bg-gray-100 px-2 py-0.5 rounded">{demand.demand_id}</span>
              <span className="text-sm font-medium text-ey-gray">{demand.title}</span>
            </div>
            <div className="flex items-center gap-2 mt-1.5 flex-wrap">
              <span className="text-xs text-gray-400">{demand.department}</span>
              <StatusBadge status={demand.status} />
              {demand.priority && <PriorityBadge priority={demand.priority} />}
              {score && <span className="text-xs text-gray-500">DPI: <strong>{score.dpi_score?.toFixed(1)}</strong></span>}
              {score?.suggested_action && <ActionBadge action={score.suggested_action} />}
              {demand.brd && (
                <span className="inline-flex items-center gap-1 text-xs bg-green-50 text-green-700 border border-green-200 px-2 py-0.5 rounded-full">
                  <CheckCircle size={10} /> BRD: {demand.brd.brd_id}
                </span>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2 flex-shrink-0">
            {demand.brd && (
              <button onClick={handleView} className="btn-ghost text-xs py-2 px-3">
                <FileText size={12} /> View BRD
              </button>
            )}
            <button
              onClick={handleGenerate}
              disabled={generating === demand.demand_id}
              className="btn-primary text-xs py-2 px-3"
            >
              {generating === demand.demand_id ? (
                <><RefreshCw size={12} className="animate-spin" /> Generating...</>
              ) : demand.brd ? (
                <><RefreshCw size={12} /> Regenerate</>
              ) : (
                <><Zap size={12} /> Generate BRD</>
              )}
            </button>
          </div>
        </div>
      </div>

      {showBRD && brdData && (
        <BRDModal
          demand={demand}
          brd={brdData}
          onClose={() => setShowBRD(false)}
          onStatusChange={async () => {
            const res = await getBRD(demand.demand_id)
            setBrdData(res.data)
          }}
        />
      )}
    </>
  )
}

export default function BRDGenerator() {
  const [demands, setDemands] = useState([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(null)

  useEffect(() => {
    fetchDemands()
  }, [])

  const fetchDemands = async () => {
    setLoading(true)
    try {
      const res = await getDemands({ limit: 50 })
      const eligible = res.data.filter(d => ['Scored', 'BRD Generated', 'Approved'].includes(d.status))
      setDemands(eligible)
    } catch (err) {
      toast.error('Failed to load demands.')
    } finally {
      setLoading(false)
    }
  }

  const handleGenerate = async (demandId) => {
    setGenerating(demandId)
    try {
      const res = await generateBRD(demandId)
      toast.success(`BRD generated for ${demandId}!`)
      await fetchDemands()
      return res.data
    } catch (err) {
      toast.error(err.response?.data?.detail || 'BRD generation failed.')
      throw err
    } finally {
      setGenerating(null)
    }
  }

  const brdCount = demands.filter(d => d.brd).length

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 text-xs text-ey-gray-mid mb-2">
          <span className="w-5 h-5 rounded-full bg-ey-yellow text-white font-bold text-[10px] flex items-center justify-center">04</span>
          Use Case 3 · BRD Generator AI Agent
        </div>
        <h1 className="text-2xl font-bold text-ey-gray">Business Requirement Document Generator</h1>
        <p className="text-sm text-ey-gray-mid mt-1">
          AI agent generates comprehensive, professional BRDs with 14 sections from scored demands.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card p-4 text-center">
          <p className="text-3xl font-bold text-ey-gray">{demands.length}</p>
          <p className="text-xs text-gray-500 mt-1">Eligible Demands</p>
        </div>
        <div className="card p-4 text-center">
          <p className="text-3xl font-bold text-green-600">{brdCount}</p>
          <p className="text-xs text-gray-500 mt-1">BRDs Generated</p>
        </div>
        <div className="card p-4 text-center">
          <p className="text-3xl font-bold text-blue-600">{demands.length - brdCount}</p>
          <p className="text-xs text-gray-500 mt-1">Pending Generation</p>
        </div>
      </div>

      {/* Agent capabilities */}
      <div className="card p-4 bg-ey-gray text-white">
        <div className="flex items-start gap-4">
          <div className="w-8 h-8 rounded-lg bg-ey-yellow flex items-center justify-center flex-shrink-0">
            <FileText size={16} className="text-white" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-semibold">BRD Generator AI Agent produces 14 comprehensive sections:</p>
            <div className="grid grid-cols-7 gap-1 mt-2">
              {BRD_SECTIONS.map(s => (
                <span key={s.key} className="text-[10px] bg-white/10 px-2 py-1 rounded text-white/70 text-center leading-tight">{s.label}</span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Demand list */}
      {loading ? (
        <div className="flex items-center justify-center py-12">
          <div className="w-8 h-8 border-4 border-ey-yellow border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <div className="space-y-3">
          {demands.length === 0 ? (
            <div className="card p-12 text-center">
              <FileText size={40} className="text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500 font-medium">No scored demands found.</p>
              <p className="text-sm text-gray-400">Run DPI scoring on demands first before generating BRDs.</p>
            </div>
          ) : (
            demands.map(d => (
              <DemandBRDCard key={d.id} demand={d} onGenerate={handleGenerate} generating={generating} />
            ))
          )}
        </div>
      )}
    </div>
  )
}
