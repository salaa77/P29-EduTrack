
import { NavLink } from 'react-router-dom'
import {
  GraduationCap,
  LayoutDashboard,
  Users,
  ChartNoAxesCombined,
  BookOpen,
  ClipboardList,
  BellRing,
  UserRound,
  Database,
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
    label: 'Évaluations',
    path: '/evaluations',
    icon: ClipboardList,
  },
  {
    label: 'Alertes pédagogiques',
    path: '/alerts',
    icon: BellRing,
  },
  {
    label: 'Espace étudiant',
    path: '/student-space',
    icon: UserRound,
  },
]

function Sidebar({ open, onClose }) {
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
        ${open ? 'translate-x-0' : '-translate-x-full'}`}
      >
        {/* Identite visuelle */}
        <div className="flex items-center gap-3 px-6 py-8">
          <div className="rounded-xl bg-blue-600 p-2.5">
            <GraduationCap size={27} />
          </div>

          <div>
            <h1 className="text-xl font-bold tracking-tight">
              EduTrack
            </h1>
            <p className="text-[11px] text-slate-400">
              Student Progress Analytics
            </p>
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
          <p className="mb-4 px-3 text-[10px] font-semibold
            tracking-[0.18em] text-slate-500">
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
                      : 'text-slate-400 hover:bg-white/5 hover:text-white'
                  }`
                }
              >
                <Icon size={19} />
                <span>{label}</span>
              </NavLink>
            ))}
          </div>
        </nav>

        {/* Informations techniques */}
        <div className="m-4 rounded-xl border border-white/10
          bg-white/5 p-4">
          <div className="flex items-center gap-2">
            <Database size={16} className="text-blue-400" />
            <span className="text-xs font-medium">
              Infrastructure
            </span>
          </div>

          <p className="mt-2 text-xs text-slate-400">
            MongoDB · FastAPI · React
          </p>

          <p className="mt-3 text-[11px] text-slate-500">
            EduTrack v1.0.0
          </p>
        </div>
      </aside>
    </>
  )
}

export default Sidebar
