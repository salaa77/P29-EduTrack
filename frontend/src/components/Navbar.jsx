
import { Menu, CalendarDays, UserRound } from 'lucide-react'
import { useLocation } from 'react-router-dom'

const pageTitles = {
  '/': 'Tableau de bord',
  '/students': 'Gestion des étudiants',
  '/progress': 'Suivi individuel',
  '/courses': 'Modules et chapitres',
  '/evaluations': 'Évaluations',
  '/alerts': 'Alertes pédagogiques',
  '/student-space': 'Espace étudiant',
}

function Navbar({ onMenuClick }) {
  const location = useLocation()

  const currentPage =
    pageTitles[location.pathname] || 'EduTrack'

  const today = new Date().toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })

  return (
    <header className="sticky top-0 z-30 flex h-20
      items-center justify-between border-b border-slate-200
      bg-white px-5 lg:px-8">

      <div className="flex items-center gap-4">
        <button
          onClick={onMenuClick}
          aria-label="Ouvrir le menu"
          className="rounded-lg p-2 text-slate-600
            hover:bg-slate-100 lg:hidden"
        >
          <Menu size={24} />
        </button>

        <div>
          <p className="text-xs text-slate-400">
            EduTrack / Espace pédagogique
          </p>

          <h2 className="mt-1 text-lg font-semibold text-slate-900">
            {currentPage}
          </h2>
        </div>
      </div>

      <div className="flex items-center gap-5">
        <div className="hidden items-center gap-2
          text-sm text-slate-500 md:flex">
          <CalendarDays size={17} />
          {today}
        </div>

        <div className="hidden h-8 w-px bg-slate-200 md:block" />

        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center
            justify-center rounded-full bg-blue-50
            text-blue-600">
            <UserRound size={21} />
          </div>

          <div className="hidden sm:block">
            <p className="text-sm font-semibold text-slate-800">
              Enseignant
            </p>
            <p className="text-xs text-slate-400">
              Mode démonstration
            </p>
          </div>
        </div>
      </div>
    </header>
  )
}

export default Navbar
