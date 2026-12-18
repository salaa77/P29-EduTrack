
import {
  Pencil,
  Trash2,
  Eye,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import EmptyState from '../ui/EmptyState'

import {
  getInitials,
  formatDate,
} from '../../utils/formatters'

function StudentTable({
  students,
  total,
  page,
  pageSize,
  setPage,
  setPageSize,
  onEdit,
  onDelete,
}) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize))

  const firstItem = total === 0
    ? 0
    : (page - 1) * pageSize + 1

  const lastItem = Math.min(page * pageSize, total)

  return (
    <div>

      {students.length === 0 ? (
        <EmptyState
          title="Aucun étudiant trouvé"
          description="Modifiez vos critères de recherche."
        />
      ) : (
        <div className="overflow-x-auto">

          <table className="w-full min-w-[850px] text-left">

            <thead className="border-y border-slate-200
              bg-slate-50 text-xs text-slate-500">
              <tr>
                <th className="px-5 py-4">Étudiant</th>
                <th className="px-5 py-4">Email</th>
                <th className="px-5 py-4">Groupe</th>
                <th className="px-5 py-4">Inscription</th>
                <th className="px-5 py-4">Statut</th>
                <th className="px-5 py-4 text-right">Actions</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">

              {students.map((student) => (
                <tr
                  key={student.student_id}
                  className="transition-colors hover:bg-slate-50"
                >

                  <td className="px-5 py-4">
                    <div className="flex items-center gap-3">

                      <div className="flex h-10 w-10 shrink-0
                        items-center justify-center rounded-full
                        bg-blue-50 text-sm font-semibold text-blue-600">

                        {getInitials(
                          student.first_name,
                          student.last_name
                        )}

                      </div>

                      <div>
                        <Link to={"/progress?student="+student.student_id} className="text-sm font-semibold text-slate-800 hover:text-blue-700 hover:underline">
                          {student.first_name} {student.last_name}
                        </Link>

                        <p className="mt-1 text-xs text-slate-500">
                          {student.student_id}
                        </p>
                      </div>
                    </div>
                  </td>

                  <td className="px-5 py-4 text-sm text-slate-500">
                    {student.email}
                  </td>

                  <td className="px-5 py-4">
                    <span className="rounded-lg bg-blue-50
                      px-3 py-1.5 text-xs font-medium text-blue-700">
                      {student.group}
                    </span>
                  </td>

                  <td className="px-5 py-4 text-sm text-slate-500">
                    {formatDate(student.enrollment_date)}
                  </td>

                  <td className="px-5 py-4">
                    <span className={`inline-flex items-center gap-1.5
                      rounded-full px-2.5 py-1 text-xs font-medium
                      ${student.status === 'active'
                        ? 'bg-emerald-50 text-emerald-700'
                        : 'bg-slate-100 text-slate-600'}`}>

                      <span className="h-1.5 w-1.5
                        rounded-full bg-current" />

                      {student.status === 'active'
                        ? 'Actif'
                        : 'Inactif'}

                    </span>
                  </td>

                  <td className="px-5 py-4">
                    <div className="flex justify-end gap-1">

                      <Link
                        to={`/progress?student=${encodeURIComponent(
                          student.student_id
                        )}`}
                        title="Consulter la progression"
                        aria-label="Consulter la progression"
                        className="rounded-lg p-2 text-slate-400
                          hover:bg-blue-50 hover:text-blue-600"
                      >
                        <Eye size={17} />
                      </Link>

                      <button
                        onClick={() => onEdit(student)}
                        title="Modifier"
                        aria-label="Modifier"
                        className="rounded-lg p-2 text-slate-400
                          hover:bg-blue-50 hover:text-blue-600"
                      >
                        <Pencil size={17} />
                      </button>

                      <button
                        onClick={() => onDelete(student)}
                        title="Supprimer"
                        aria-label="Supprimer"
                        className="rounded-lg p-2 text-slate-400
                          hover:bg-red-50 hover:text-red-600"
                      >
                        <Trash2 size={17} />
                      </button>

                    </div>
                  </td>

                </tr>
              ))}

            </tbody>
          </table>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between
        gap-4 border-t border-slate-200 px-5 py-4">

        <p className="text-xs text-slate-500">
          Affichage de {firstItem} à {lastItem} sur {total} étudiants
        </p>

        <div className="flex items-center gap-3">

          <select
            aria-label="Étudiants par page"
            value={pageSize}
            onChange={(e) => setPageSize(Number(e.target.value))}
            className="rounded-lg border border-slate-200
              px-3 py-2 text-xs text-slate-600"
          >
            <option value={10}>10 / page</option>
            <option value={20}>20 / page</option>
            <option value={50}>50 / page</option>
          </select>

          <button
            aria-label="Page précédente"
            disabled={page <= 1}
            onClick={() => setPage(page - 1)}
            className="rounded-lg border border-slate-200 p-2
              hover:bg-slate-100 disabled:opacity-30"
          >
            <ChevronLeft size={16} />
          </button>

          <span className="text-xs font-medium text-slate-600">
            {page} / {totalPages}
          </span>

          <button
            aria-label="Page suivante"
            disabled={page >= totalPages}
            onClick={() => setPage(page + 1)}
            className="rounded-lg border border-slate-200 p-2
              hover:bg-slate-100 disabled:opacity-30"
          >
            <ChevronRight size={16} />
          </button>

        </div>
      </div>
    </div>
  )
}

export default StudentTable
