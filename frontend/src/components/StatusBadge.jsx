const STATUS_CONFIG = {
  'New': { bg: 'bg-blue-50', text: 'text-blue-700', border: 'border-blue-200', dot: 'bg-blue-500' },
  'Under Review': { bg: 'bg-purple-50', text: 'text-purple-700', border: 'border-purple-200', dot: 'bg-purple-500' },
  'Duplicate': { bg: 'bg-orange-50', text: 'text-orange-700', border: 'border-orange-200', dot: 'bg-orange-500' },
  'Scored': { bg: 'bg-cyan-50', text: 'text-cyan-700', border: 'border-cyan-200', dot: 'bg-cyan-500' },
  'BRD Generated': { bg: 'bg-indigo-50', text: 'text-indigo-700', border: 'border-indigo-200', dot: 'bg-indigo-500' },
  'Approved': { bg: 'bg-green-50', text: 'text-green-700', border: 'border-green-200', dot: 'bg-green-500' },
  'Rejected': { bg: 'bg-red-50', text: 'text-red-700', border: 'border-red-200', dot: 'bg-red-500' },
}

const PRIORITY_CONFIG = {
  'Critical': { bg: 'bg-red-50', text: 'text-red-700', border: 'border-red-200' },
  'High': { bg: 'bg-orange-50', text: 'text-orange-700', border: 'border-orange-200' },
  'Medium': { bg: 'bg-yellow-50', text: 'text-yellow-700', border: 'border-yellow-200' },
  'Low': { bg: 'bg-gray-50', text: 'text-gray-600', border: 'border-gray-200' },
}

export function StatusBadge({ status }) {
  const cfg = STATUS_CONFIG[status] || { bg: 'bg-gray-50', text: 'text-gray-600', border: 'border-gray-200', dot: 'bg-gray-400' }
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border ${cfg.bg} ${cfg.text} ${cfg.border}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot}`} />
      {status}
    </span>
  )
}

export function PriorityBadge({ priority }) {
  if (!priority) return null
  const cfg = PRIORITY_CONFIG[priority] || PRIORITY_CONFIG['Low']
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cfg.bg} ${cfg.text} ${cfg.border}`}>
      {priority}
    </span>
  )
}

export function ActionBadge({ action }) {
  const map = {
    'Fast-track': 'bg-ey-yellow text-white font-bold',
    'Approve': 'bg-green-100 text-green-800',
    'Defer': 'bg-yellow-100 text-yellow-800',
    'Reject': 'bg-red-100 text-red-800',
    'Escalate': 'bg-purple-100 text-purple-800',
  }
  const cls = map[action] || 'bg-gray-100 text-gray-700'
  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold ${cls}`}>
      {action}
    </span>
  )
}
