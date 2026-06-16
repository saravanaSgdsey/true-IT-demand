import { NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, PlusCircle, GitMerge, BarChart3, FileText, ChevronRight
} from 'lucide-react'

const nav = [
  { path: '/dashboard', icon: LayoutDashboard, label: 'Dashboard', desc: 'Overview & KPIs' },
  {
    section: 'WORKFLOW',
    items: [
      { path: '/intake', icon: PlusCircle, label: 'Demand Intake', desc: 'UC1: Submit demands', step: '01' },
      { path: '/deduplication', icon: GitMerge, label: 'De-Duplication', desc: 'UC1: AI dedup agent', step: '02' },
      { path: '/scoring', icon: BarChart3, label: 'DPI Scoring', desc: 'UC2: Prioritization', step: '03' },
      { path: '/brd', icon: FileText, label: 'BRD Generator', desc: 'UC3: Generate BRD', step: '04' },
    ]
  }
]

export default function Sidebar() {
  return (
    <aside className="w-64 flex-shrink-0 bg-ey-gray flex flex-col h-screen sticky top-0">
      {/* Logo */}
      <div className="px-6 py-5 border-b border-white/10">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-ey-yellow rounded-lg flex items-center justify-center shadow-sm">
            <span className="text-white font-black text-sm tracking-tight">T</span>
          </div>
          <div>
            <p className="text-white font-bold text-sm leading-tight">True ITDM</p>
            <p className="text-white/40 text-[10px] uppercase tracking-wide">AI Demand Management</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 overflow-y-auto space-y-1">
        {nav.map((item, idx) => {
          if (item.section) {
            return (
              <div key={idx}>
                <p className="text-white/30 text-[10px] font-semibold uppercase tracking-widest px-3 pt-4 pb-2">
                  {item.section}
                </p>
                {item.items.map((sub) => (
                  <NavLink
                    key={sub.path}
                    to={sub.path}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3 py-2.5 rounded-lg mb-0.5 transition-all group ${
                        isActive
                          ? 'bg-ey-yellow text-white'
                          : 'text-white/70 hover:bg-white/10 hover:text-white'
                      }`
                    }
                  >
                    {({ isActive }) => (
                      <>
                        <div className={`w-6 h-6 flex items-center justify-center rounded text-xs font-bold flex-shrink-0 ${isActive ? 'bg-white/20 text-white' : 'bg-white/10 text-white/50 group-hover:bg-white/20'}`}>
                          {sub.step}
                        </div>
                        <div className="min-w-0">
                          <p className="text-sm font-medium leading-tight truncate">{sub.label}</p>
                          <p className={`text-[10px] truncate ${isActive ? 'text-white/70' : 'text-white/35'}`}>{sub.desc}</p>
                        </div>
                      </>
                    )}
                  </NavLink>
                ))}
              </div>
            )
          }
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${
                  isActive ? 'bg-ey-yellow text-white' : 'text-white/70 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <item.icon size={18} className="flex-shrink-0" />
                  <span className="text-sm font-medium">{item.label}</span>
                </>
              )}
            </NavLink>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="px-4 py-4 border-t border-white/10">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-full bg-ey-yellow flex items-center justify-center">
            <span className="text-white text-xs font-bold">AI</span>
          </div>
          <div>
            <p className="text-white text-xs font-medium">ITDM AI Agents</p>
            <p className="text-green-400 text-[10px] flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-green-400 inline-block animate-pulse" />
              Online · Azure OpenAI
            </p>
          </div>
        </div>
      </div>
    </aside>
  )
}
