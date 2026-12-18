import { useState, useMemo } from 'react'

import {
  Users,
  UserCheck,
  UserMinus,
  Layers,
  UserPlus,
  RefreshCw,
} from 'lucide-react'

import StatCard from '../components/ui/StatCard'
import LoadingState from '../components/ui/LoadingState'
import ErrorState from '../components/ui/ErrorState'

import StudentFilters from '../components/students/StudentFilters'
import StudentTable from '../components/students/StudentTable'
import StudentForm from '../components/students/StudentForm'
import DeleteStudentModal from '../components/students/DeleteStudentModal'

import useStudents from '../hooks/useStudents'

function normalize(value) {
  return String(value ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim()
}

function Students() {
  const {
    students,
    loading,
    error,
    saving,
    loadStudents,
    addStudent,
    editStudent,
    removeStudent,
  } = useStudents()

  const [search, setSearch] = useState('')
  const [group, setGroup] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)

  const [formOpen, setFormOpen] = useState(false)
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [studentToDelete, setStudentToDelete] = useState(null)

  const groups = useMemo(
    () => [...new Set(students.map((student) => student.group))].sort(),
    [students],
  )

  const activeCount = students.filter(
    (student) => student.status === 'active',
  ).length

  const inactiveCount = students.filter(
    (student) => student.status === 'inactive',
  ).length

  const filteredStudents = useMemo(() => {
    const query = normalize(search)

    return students
      .filter((student) => {
        const searchableText = normalize(
          `${student.student_id} ${student.first_name}
          ${student.last_name} ${student.email}`,
        )

        return (
          searchableText.includes(query) &&
          (!group || student.group === group) &&
          (!status || student.status === status)
        )
      })
      .sort((a, b) =>
        a.student_id.localeCompare(b.student_id, undefined, { numeric: true }),
      )
  }, [students, search, group, status])

  const totalPages = Math.max(1, Math.ceil(filteredStudents.length / pageSize))

  const currentPage = Math.min(page, totalPages)

  const visibleStudents = filteredStudents.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize,
  )

  const nextId = useMemo(() => {
    const maxId = students.reduce((max, student) => {
      const match = /^STU(\d+)$/.exec(student.student_id)
      const number = match ? Number(match[1]) : 0

      return Math.max(max, number)
    }, 0)

    return `STU${String(maxId + 1).padStart(3, '0')}`
  }, [students])

  function resetFilters() {
    setSearch('')
    setGroup('')
    setStatus('')
    setPage(1)
  }

  function openCreateForm() {
    setSelectedStudent(null)
    setFormOpen(true)
  }

  function openEditForm(student) {
    setSelectedStudent(student)
    setFormOpen(true)
  }

  async function handleFormSubmit(data) {
    if (selectedStudent) {
      const result = await editStudent(selectedStudent.student_id, data)
      if (
        result === true &&
        ((group && group !== data.group) ||
          (status && status !== data.status) ||
          search)
      ) {
        resetFilters()
        setSearch(selectedStudent.student_id)
      }
      return result
    }

    const result = await addStudent(data)
    if (result === true) {
      resetFilters()
      setSearch(data.student_id)
    }
    return result
  }

  return (
    <div className="mx-auto max-w-[1600px] space-y-7">
      <div
        className="flex flex-wrap items-center
        justify-between gap-4"
      >
        <div>
          <h1
            className="text-2xl font-bold
            tracking-tight text-slate-900 lg:text-3xl"
          >
            Gestion des étudiants
          </h1>

          <p className="mt-1.5 text-sm text-slate-500">
            Gérez les inscriptions et les profils pédagogiques.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={loadStudents}
            disabled={loading || saving}
            aria-label="Actualiser les étudiants"
            className="rounded-xl border border-slate-200
              bg-white p-3 text-slate-500
              hover:text-blue-600 disabled:opacity-50"
          >
            <RefreshCw size={18} className={loading ? 'animate-spin' : ''} />
          </button>

          <button
            onClick={openCreateForm}
            disabled={loading || saving || Boolean(error)}
            className="flex items-center gap-2 rounded-xl
              bg-blue-600 px-5 py-3 text-sm font-medium
              text-white shadow-sm hover:bg-blue-700
              disabled:opacity-50"
          >
            <UserPlus size={18} />
            Nouvel étudiant
          </button>
        </div>
      </div>

      {loading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={error} onRetry={loadStudents} />
      ) : (
        <>
          <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard
              title="Total des étudiants"
              value={students.length}
              description="Étudiants enregistrés"
              icon={Users}
              color="blue"
            />

            <StatCard
              title="Étudiants actifs"
              value={activeCount}
              description="Statut actif"
              icon={UserCheck}
              color="green"
            />

            <StatCard
              title="Étudiants inactifs"
              value={inactiveCount}
              description="Statut inactif"
              icon={UserMinus}
              color="amber"
            />

            <StatCard
              title="Groupes pédagogiques"
              value={groups.length}
              description="Groupes représentés"
              icon={Layers}
              color="purple"
            />
          </div>

          <section
            className="overflow-hidden rounded-2xl
            border border-slate-200 bg-white shadow-sm"
          >
            <div className="space-y-5 p-5 lg:p-6">
              <div>
                <h2 className="font-semibold text-slate-900">
                  Liste des étudiants
                </h2>

                <p className="mt-1 text-xs text-slate-500">
                  {filteredStudents.length} étudiant(s) correspondant aux
                  critères sélectionnés
                </p>
              </div>

              <StudentFilters
                search={search}
                setSearch={(value) => {
                  setSearch(value)
                  setPage(1)
                }}
                group={group}
                setGroup={(value) => {
                  setGroup(value)
                  setPage(1)
                }}
                status={status}
                setStatus={(value) => {
                  setStatus(value)
                  setPage(1)
                }}
                groups={groups}
                onReset={resetFilters}
              />
            </div>

            <StudentTable
              students={visibleStudents}
              total={filteredStudents.length}
              page={currentPage}
              pageSize={pageSize}
              setPage={setPage}
              setPageSize={(value) => {
                setPageSize(value)
                setPage(1)
              }}
              onEdit={openEditForm}
              onDelete={setStudentToDelete}
            />
          </section>
        </>
      )}

      {formOpen && (
        <StudentForm
          student={selectedStudent}
          nextId={nextId}
          saving={saving}
          onClose={() => setFormOpen(false)}
          onSubmit={handleFormSubmit}
        />
      )}

      {studentToDelete && (
        <DeleteStudentModal
          student={studentToDelete}
          saving={saving}
          onClose={() => setStudentToDelete(null)}
          onConfirm={removeStudent}
        />
      )}
    </div>
  )
}

export default Students
