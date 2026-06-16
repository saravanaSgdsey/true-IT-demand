import { useEffect, useState } from 'react'
import { getDashboard } from '../services/api'
import { StatusBadge, PriorityBadge } from '../components/StatusBadge'
import { Link } from 'react-router-dom'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, PieChart, Pie, Legend
} from 'recharts'
import { TrendingUp, Inbox, GitMerge, BarChart3, FileText, CheckCircle, XCircle, AlertCircle } from 'lucide-react'

const STATUS_COLORS = {
  New: '#3b82f6', 'Under Review': '#8b5cf6', Duplicate: '#f97316',
  Scored: '#06b6d4', 'BRD Generated': '#6366f1', Approved: '#22c55e', Rejected: '#ef4444'
}

function StatCard({ icon: Icon, label, value, sub, color = 'bg-ey-yellow' }) {
  return (
    <div className="card p-5 flex items-start gap-4">
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0 ${color}`}>
        <Icon size={20} className="text-white" />
      </div>
      <div>
        <p className="text-2xl font-bold text-ey-gray">{value ?? '–'}</p>
        <p className="text-sm font-medium text-ey-gray-mid">{label}</p>
        {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
      </div>
    </div>
  )
}

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getDashboard()
      .then(r => setStats(r.data))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="p-8 flex items-center justify-center h-full">
      <div className="flex flex-col items-center gap-3">
        <div className="w-8 h-8 border-4 border-ey-yellow border-t-transparent rounded-full animate-spin" />
        <p className="text-sm text-gray-500">Loading dashboard...</p>
      </div>
    </div>
  )

  const statusData = stats ? Object.entries(stats.by_status).map(([k, v]) => ({ name: k, value: v, color: STATUS_COLORS[k] || '#ccc' })) : []
  const deptData = stats ? Object.entries(stats.by_department).map(([k, v]) => ({ name: k, demands: v })) : []

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-ey-gray">ITDM AI Platform</h1>
          <p className="text-sm text-ey-gray-mid mt-1">IT Demand Management · AI-Assisted Workflow</p>
        </div>
        <Link to="/intake" className="btn-primary">
          <span className="text-lg leading-none">+</span> New Demand
        </Link>
      </div>

      {/* Workflow Steps Banner */}
      <div className="card p-4">
        <div className="flex items-center gap-0">
          {[
            { num: '01', label: 'Demand Intake', icon: Inbox, path: '/intake' },
            { num: '02', label: 'De-Duplication AI', icon: GitMerge, path: '/deduplication' },
            { num: '03', label: 'DPI Scoring AI', icon: BarChart3, path: '/scoring' },
            { num: '04', label: 'BRD Generator AI', icon: FileText, path: '/brd' },
          ].map((step, i) => (
            <div key={step.num} className="flex items-center flex-1">
              <Link to={step.path} className="flex items-center gap-2 group flex-1">
                <div className="w-8 h-8 rounded-full bg-ey-gray flex items-center justify-center text-ey-yellow text-xs font-bold flex-shrink-0 group-hover:bg-ey-yellow group-hover:text-white transition-colors">
                  {step.num}
                </div>
                <div>
                  <p className="text-xs font-semibold text-ey-gray group-hover:text-ey-yellow transition-colors">{step.label}</p>
                </div>
              </Link>
              {i < 3 && <div className="flex-shrink-0 mx-2 text-gray-300">→</div>}
            </div>
          ))}
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={Inbox} label="Total Demands" value={stats?.total_demands} color="bg-ey-yellow" />
        <StatCard icon={AlertCircle} label="Pending Review" value={(stats?.new_demands || 0) + (stats?.by_status?.['Under Review'] || 0)} color="bg-blue-500" />
        <StatCard icon={BarChart3} label="Avg DPI Score" value={stats?.avg_dpi_score ? `${stats.avg_dpi_score}/100` : '–'} color="bg-cyan-500" />
        <StatCard icon={CheckCircle} label="Approved" value={stats?.approved_demands} sub="Ready for delivery" color="bg-green-500" />
        <StatCard icon={GitMerge} label="Duplicates Found" value={stats?.duplicate_demands} color="bg-orange-500" />
        <StatCard icon={BarChart3} label="Scored" value={stats?.scored_demands} color="bg-indigo-500" />
        <StatCard icon={FileText} label="BRDs Generated" value={stats?.brd_generated} color="bg-purple-500" />
        <StatCard icon={XCircle} label="Rejected" value={stats?.rejected_demands} color="bg-red-500" />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-2 gap-6">
        {/* By Department */}
        <div className="card">
          <div className="card-header">
            <h3 className="font-semibold text-ey-gray text-sm">Demands by Department</h3>
          </div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={deptData} layout="vertical" margin={{ left: 10, right: 20 }}>
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={120} />
                <Tooltip contentStyle={{ fontSize: 12 }} />
                <Bar dataKey="demands" fill="#2E2E38" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* By Status */}
        <div className="card">
          <div className="card-header">
            <h3 className="font-semibold text-ey-gray text-sm">Demands by Status</h3>
          </div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie
                  data={statusData}
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={90}
                  dataKey="value"
                  paddingAngle={2}
                >
                  {statusData.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip formatter={(v, n) => [v, n]} contentStyle={{ fontSize: 12 }} />
                <Legend iconSize={10} wrapperStyle={{ fontSize: 11 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Demands */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <h3 className="font-semibold text-ey-gray text-sm">Recent Demands</h3>
          <Link to="/intake" className="text-xs text-ey-gray-mid hover:text-ey-gray">View all →</Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="text-left px-6 py-3 text-xs font-semibold text-ey-gray-mid uppercase tracking-wide">ID</th>
                <th className="text-left px-6 py-3 text-xs font-semibold text-ey-gray-mid uppercase tracking-wide">Title</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-ey-gray-mid uppercase tracking-wide">Department</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-ey-gray-mid uppercase tracking-wide">Status</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-ey-gray-mid uppercase tracking-wide">Priority</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-ey-gray-mid uppercase tracking-wide">Submitted</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {stats?.recent_demands?.map(d => (
                <tr key={d.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-3">
                    <Link to={`/demands/${d.demand_id}`} className="font-mono text-xs font-semibold text-ey-gray hover:text-ey-yellow transition-colors">
                      {d.demand_id}
                    </Link>
                  </td>
                  <td className="px-6 py-3">
                    <Link to={`/demands/${d.demand_id}`} className="text-sm text-ey-gray hover:underline line-clamp-1 max-w-xs">
                      {d.title}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-gray-500 text-xs">{d.department}</td>
                  <td className="px-4 py-3"><StatusBadge status={d.status} /></td>
                  <td className="px-4 py-3"><PriorityBadge priority={d.priority} /></td>
                  <td className="px-4 py-3 text-gray-400 text-xs">{d.submitted_at ? new Date(d.submitted_at).toLocaleDateString() : '–'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
