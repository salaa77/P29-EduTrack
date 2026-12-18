
import { useState, useEffect, useRef } from 'react'
import { AlertTriangle, Trash2, LoaderCircle } from 'lucide-react'

function DeleteStudentModal({
  student,
  saving,
  onClose,
  onConfirm,
}) {
  const [error,setError]=useState(null)
  const dialogRef = useRef(null)

  useEffect(() => {
    const dialog = dialogRef.current
    dialog.showModal()

    return () => dialog.close()
  }, [])

  async function handleConfirm() {
    const success = await onConfirm(student.student_id)

    if (success===true) onClose()
    else setError(success)
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="delete-student-title"
      onCancel={(event) => {
        event.preventDefault()
        if (!saving) onClose()
      }}
      className="fixed inset-0 m-auto
        w-[calc(100%-2rem)] max-w-md rounded-2xl
        bg-white p-6 shadow-2xl backdrop:bg-slate-950/50"
    >
      <div className="mb-5 flex h-14 w-14
        items-center justify-center rounded-full bg-red-50">
        <AlertTriangle size={27} className="text-red-600" />
      </div>

      <h2
        id="delete-student-title"
        className="text-xl font-bold text-slate-900"
      >
        Supprimer cet étudiant ?
      </h2>

      <p className="mt-3 text-sm leading-relaxed text-slate-600">
        Vous êtes sur le point de supprimer
        {' '}
        <strong>
          {student.first_name} {student.last_name}
        </strong>
        {' '}
        ({student.student_id}).
      </p>

      <div className="mt-4 rounded-xl bg-red-50 p-4
        text-sm leading-relaxed text-red-700">
        Ses activités et ses évaluations seront également
        supprimées. Cette opération est irréversible.
      </div>

      {error && <p role="alert" className="px-5 py-2 text-sm text-red-700">{error}</p>}
      <div className="mt-6 flex justify-end gap-3">

        <button
          disabled={saving}
          onClick={onClose}
          className="rounded-xl border border-slate-200
            px-4 py-2.5 text-sm text-slate-600"
        >
          Annuler
        </button>

        <button
          disabled={saving}
          onClick={handleConfirm}
          className="flex items-center gap-2 rounded-xl
            bg-red-600 px-4 py-2.5 text-sm font-medium
            text-white hover:bg-red-700 disabled:opacity-60"
        >
          {saving
            ? <LoaderCircle size={16} className="animate-spin" />
            : <Trash2 size={16} />}

          {saving ? 'Suppression...' : 'Supprimer'}
        </button>

      </div>
    </dialog>
  )
}

export default DeleteStudentModal
