import { NavLink } from 'react-router-dom'
import { MessageSquareText, LayoutDashboard, Sparkles } from 'lucide-react'

const navItems = [
  { to: '/', icon: MessageSquareText, label: 'Chat' },
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
]

export default function Sidebar() {
  return (
    <aside className="w-64 bg-blue-950 text-white flex flex-col shrink-0">
      <div className="p-6 border-b border-blue-800/50">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-blue-500 flex items-center justify-center">
            <Sparkles size={20} className="text-white" />
          </div>
          <div>
            <h1 className="text-base font-semibold leading-tight">BI Agentique</h1>
            <p className="text-xs text-blue-300/80">Autonomous Analyst</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 p-3 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150 ${
                isActive
                  ? 'bg-blue-500/20 text-blue-200'
                  : 'text-blue-300/70 hover:text-blue-200 hover:bg-blue-800/30'
              }`
            }
          >
            <item.icon size={18} />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-blue-800/50">
        <p className="text-xs text-blue-400/60">v1.0 &middot; Olist E-commerce</p>
        <p className="text-xs text-blue-400/40 mt-0.5">2026</p>
      </div>
    </aside>
  )
}
