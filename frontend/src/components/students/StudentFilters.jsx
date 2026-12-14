
import { Search, RotateCcw } from 'lucide-react'

const inputClass = `rounded-xl border border-slate-200
  bg-white px-4 py-2.5 text-sm text-slate-700
  outline-none focus:border-blue-500 focus:ring-2
  focus:ring-blue-100`

function StudentFilters({
  search,
  setSearch,
  group,
  setGroup,
  status,
  setStatus,
  groups,
  onReset,
}) {
  return (
    <div className="flex flex-wrap items-center gap-3">

      <div className="relative min-w-[220px] flex-1">
        <Search
          size={18}
          className="absolute left-3.5 top-3 text-slate-400"
        />

        <input
          type="search"
          aria-label="Rechercher un étudiant"
          placeholder="Nom, prénom, identifiant, email..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className={`${inputClass} w-full pl-10`}
        />
      </div>

      <select
        aria-label="Filtrer par groupe"
        value={group}
        onChange={(e) => setGroup(e.target.value)}
        className={inputClass}
      >
        <option value="">Tous les groupes</option>

        {groups.map((item) => (
          <option key={item} value={item}>
            Groupe {item}
          </option>
        ))}
      </select>

      <select
        aria-label="Filtrer par statut"
        value={status}
        onChange={(e) => setStatus(e.target.value)}
        className={inputClass}
      >
        <option value="">Tous les statuts</option>
        <option value="active">Actif</option>
        <option value="inactive">Inactif</option>
      </select>

      <button
        onClick={onReset}
        className="flex items-center gap-2 rounded-xl
          border border-slate-200 px-4 py-2.5 text-sm
          text-slate-600 hover:bg-slate-50"
      >
        <RotateCcw size={16} />
        Réinitialiser
      </button>

    </div>
  )
}

export default StudentFilters
