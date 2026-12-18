import Account from './Account'

import { NavLink } from 'react-router-dom'
import {
  GraduationCap,
  LayoutDashboard,
  Users,
  ChartNoAxesCombined,
  BookOpen,
  ClipboardList,
  BellRing,
  X,
} from 'lucide-react'

const navigation = [
  {
    label: 'Tableau de bord',
    path: '/',
    icon: LayoutDashboard,
  },
  {
    label: 'Étudiants',
    path: '/students',
    icon: Users,
  },
  {
    label: 'Suivi individuel',
    path: '/progress',
    icon: ChartNoAxesCombined,
  },
  {
    label: 'Modules et chapitres',
    path: '/courses',
    icon: BookOpen,
  },
  {
    label: 'Analyses des notes',
    path: '/evaluations',
    icon: ClipboardList,
  },
  {
    label: 'Risque pédagogique',
    path: '/alerts',
    icon: BellRing,
  },
]

function Sidebar({ open, onClose, account }) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/50 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64
        flex-col bg-[#101b33] text-white transition-transform
        duration-300 lg:translate-x-0
        ${open ? 'translate-x-0' : '-translate-x-full invisible lg:visible'}`}
      >
        {/* Identite visuelle */}
        <div className="flex items-center gap-3 px-4 py-7">
          <div className="rounded-xl bg-blue-600 p-2.5">
            <GraduationCap size={23} />
          </div>

          <div>
            <h1 className="text-xl font-bold tracking-tight">EduTrack</h1>
            <p className="text-xs text-slate-300">Intelligence pédagogique</p>
          </div>

          <button
            onClick={onClose}
            aria-label="Fermer le menu"
            className="ml-auto lg:hidden"
          >
            <X size={20} />
          </button>
        </div>

        <div className="mx-5 border-t border-white/10" />

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto px-4 py-7">
          <p
            className="mb-4 px-3 text-[11px] font-semibold
            tracking-[0.14em] text-slate-300"
          >
            ESPACE PÉDAGOGIQUE
          </p>

          <div className="space-y-1.5">
            {navigation.map(({ label, path, icon: Icon }) => (
              <NavLink
                key={path}
                to={path}
                end={path === '/'}
                onClick={onClose}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-3
                  text-sm font-medium transition-colors
                  ${
                    isActive
                      ? 'bg-blue-600 text-white shadow-lg shadow-blue-950/20'
                      : 'text-slate-300 hover:bg-white/5 hover:text-white'
                  }`
                }
              >
                <Icon size={19} />
                <span>{label}</span>
              </NavLink>
            ))}
          </div>
        </nav>

        <div className="mx-4 border-t border-white/15 py-5">
          <Account {...account} />
        </div>
      </aside>
    </>
  )
}

export default Sidebar
