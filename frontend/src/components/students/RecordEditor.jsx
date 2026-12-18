import { useState, useRef } from 'react'
import { PencilLine } from 'lucide-react'
import toast from 'react-hot-toast'
import { updateEvaluation, updateActivity } from '../../api/students'
import { errorMessage } from '../../api/api'
import { formatNumber } from '../../utils/formatters'

const activityFields = [
  ['progress', 'Progression (%)', 100],
  ['time_spent_minutes', 'Temps passé (min)'],
  ['attempts', 'Tentatives'],
]
export default function RecordEditor({ id, chapter, refresh, record, grade }) {
  const dialog = useRef(null)
  const lock = useRef(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const fields = grade ? [['score', 'Note sur 20', 20]] : activityFields
  const title = (grade ? 'Note' : 'Activité') + ' · ' + chapter.title
  async function save(e) {
    e.preventDefault()
    if (lock.current) return
    const values = Object.fromEntries(
      [...new FormData(e.currentTarget)].map(([key, v]) => [key, Number(v)]),
    )
    if (
      !grade &&
      values.progress === 0 &&
      (values.time_spent_minutes || values.attempts)
    ) {
      setError(
        'À 0 % de progression, le temps et les tentatives doivent être à zéro.',
      )
      return
    }
    lock.current = true
    setBusy(true)
    try {
      if (grade) await updateEvaluation(id, chapter.chapter_id, values.score)
      else await updateActivity(id, chapter.chapter_id, values)
      dialog.current?.close()
      toast.success('Enregistrement effectué.')
      refresh()
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      lock.current = false
      setBusy(false)
    }
  }
  return (
    <>
      <button
        className="flex items-center gap-2 text-blue-700 py-2"
        aria-label={title}
        onClick={() => {
          setError('')
          dialog.current.querySelector('form').reset()
          dialog.current.showModal()
        }}
      >
        <PencilLine size={15} />
        {record
          ? grade
            ? formatNumber(record.score, 2)
            : 'Modifier'
          : 'Saisir'}
      </button>
      <dialog
        ref={dialog}
        aria-label={title}
        onCancel={(e) => {
          if (busy) e.preventDefault()
        }}
        className="m-auto w-[90%] max-w-md rounded-2xl backdrop:bg-slate-950/50 p-6 whitespace-normal"
      >
        <form onSubmit={save} className="space-y-5">
          <h2 className="text-lg font-bold">{title}</h2>
          {grade && record && (
            <p className="muted">
              L’enregistrement remplacera la note et sa date.
            </p>
          )}
          {fields.map(([key, label, max]) => (
            <label key={key} className="block">
              {label}
              <input
                className="action mt-2 w-full"
                type="number"
                name={key}
                required
                min={0}
                max={max}
                step={grade ? 'any' : 1}
                readOnly={busy}
                defaultValue={record?.[key] ?? ''}
              />
            </label>
          ))}
          {error && (
            <p role="alert" className="text-red-700">
              {error}
            </p>
          )}
          <div className="flex flex-wrap justify-end gap-2">
            <button
              className="action"
              type="button"
              disabled={busy}
              onClick={() => dialog.current.close()}
            >
              Annuler
            </button>
            <button
              className="rounded-xl bg-blue-600 text-white px-4 py-3"
              disabled={busy}
            >
              {busy ? 'Enregistrement…' : 'Enregistrer'}
            </button>
          </div>
        </form>
      </dialog>
    </>
  )
}
