import { useState, useEffect, useRef } from 'react'
import { X, Save, LoaderCircle } from 'lucide-react'

const inputClass = `mt-1.5 w-full rounded-xl border
  border-slate-200 px-4 py-3 text-sm outline-none
  focus:border-blue-500 focus:ring-2 focus:ring-blue-100
  disabled:bg-slate-100 disabled:text-slate-500`

function StudentForm({ student, nextId, onClose, onSubmit, saving }) {
  const isEditing = Boolean(student)
  const [error, setError] = useState(null)
  const dialogRef = useRef(null)

  const [form, setForm] = useState({
    student_id: student?.student_id || nextId,
    first_name: student?.first_name || '',
    last_name: student?.last_name || '',
    email: student?.email || '',
    group: student?.group || 'G1',
    status: student?.status || 'active',
  })

  useEffect(() => {
    const dialog = dialogRef.current
    dialog.showModal()

    return () => dialog.close()
  }, [])

  function handleChange(event) {
    const { name, value } = event.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()

    const payload = {
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      email: form.email.trim().toLowerCase(),
      group: form.group,
      status: form.status,
    }

    if (payload.first_name.length < 2 || payload.last_name.length < 2) {
      return setError(
        'Le nom et le prénom doivent contenir au moins deux caractères.',
      )
    }

    if (!isEditing) {
      payload.student_id = form.student_id.trim().toUpperCase()
    }

    const success = await onSubmit(payload)

    if (success === true) onClose()
    else setError(success)
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="student-form-title"
      onCancel={(event) => {
        event.preventDefault()
        if (!saving) onClose()
      }}
      className="fixed inset-0 m-auto max-h-[90vh]
        w-[calc(100%-2rem)] max-w-xl overflow-y-auto
        rounded-2xl bg-white p-0 shadow-2xl
        backdrop:bg-slate-950/50"
    >
      <form onSubmit={handleSubmit}>
        <div
          className="flex items-start justify-between
          border-b border-slate-200 p-6"
        >
          <div>
            <h2
              id="student-form-title"
              className="text-xl font-bold text-slate-900"
            >
              {isEditing ? 'Modifier un étudiant' : 'Nouvel étudiant'}
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Renseignez les informations pédagogiques.
            </p>
          </div>

          <button
            type="button"
            aria-label="Fermer"
            disabled={saving}
            onClick={onClose}
            className="rounded-lg p-2 text-slate-400
              hover:bg-slate-100"
          >
            <X size={21} />
          </button>
        </div>

        <fieldset disabled={saving} className="space-y-5 p-6">
          <label className="block text-sm font-medium text-slate-700">
            Identifiant étudiant
            <input
              name="student_id"
              value={form.student_id}
              onChange={handleChange}
              disabled={isEditing}
              pattern="STU[0-9]{3,}"
              required
              className={inputClass}
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="text-sm font-medium text-slate-700">
              Prénom
              <input
                name="first_name"
                value={form.first_name}
                onChange={handleChange}
                required
                minLength={2}
                maxLength={50}
                className={inputClass}
              />
            </label>

            <label className="text-sm font-medium text-slate-700">
              Nom
              <input
                name="last_name"
                value={form.last_name}
                onChange={handleChange}
                required
                minLength={2}
                maxLength={50}
                className={inputClass}
              />
            </label>
          </div>

          <label className="block text-sm font-medium text-slate-700">
            Adresse email
            <input
              type="email"
              pattern=".+@.+[.].+"
              name="email"
              value={form.email}
              onChange={handleChange}
              required
              maxLength={254}
              className={inputClass}
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="text-sm font-medium text-slate-700">
              Groupe pédagogique
              <select
                name="group"
                value={form.group}
                onChange={handleChange}
                className={inputClass}
              >
                {['G1', 'G2', 'G3', 'G4'].map((group) => (
                  <option key={group} value={group}>
                    {group}
                  </option>
                ))}
              </select>
            </label>

            <label className="text-sm font-medium text-slate-700">
              Statut
              <select
                name="status"
                value={form.status}
                onChange={handleChange}
                className={inputClass}
              >
                <option value="active">Actif</option>
                <option value="inactive">Inactif</option>
              </select>
            </label>
          </div>
        </fieldset>

        {error && (
          <p role="alert" className="px-5 py-2 text-sm text-red-700">
            {error}
          </p>
        )}
        <div
          className="flex justify-end gap-3
          border-t border-slate-200 bg-slate-50 p-5"
        >
          <button
            type="button"
            disabled={saving}
            onClick={onClose}
            className="rounded-xl border border-slate-200
              bg-white px-5 py-3 text-sm text-slate-600"
          >
            Annuler
          </button>

          <button
            type="submit"
            disabled={saving}
            className="flex items-center gap-2 rounded-xl
              bg-blue-600 px-5 py-3 text-sm font-medium
              text-white hover:bg-blue-700 disabled:opacity-60"
          >
            {saving ? (
              <LoaderCircle size={17} className="animate-spin" />
            ) : (
              <Save size={17} />
            )}

            {saving ? 'Enregistrement...' : 'Enregistrer'}
          </button>
        </div>
      </form>
    </dialog>
  )
}

export default StudentForm
