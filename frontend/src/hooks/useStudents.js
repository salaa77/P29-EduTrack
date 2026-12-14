
import { useState, useEffect, useCallback } from 'react'
import toast from 'react-hot-toast'

import {
  getStudents,
  createStudent,
  updateStudent,
  deleteStudent,
} from '../api/students'

function getErrorMessage(error) {
  const status = error.response?.status
  const detail = error.response?.data?.detail

  if (status === 409) {
    return 'Cet identifiant ou cette adresse email existe déjà.'
  }

  if (status === 422) {
    return 'Veuillez vérifier les informations saisies.'
  }

  if (status === 404) {
    return 'Étudiant introuvable.'
  }

  if (status === 400 && typeof detail === 'string') {
    return detail
  }

  return 'Une erreur est survenue. Veuillez réessayer.'
}

export default function useStudents() {
  const [students, setStudents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  const loadStudents = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const result = await getStudents()

      if (!Array.isArray(result)) {
        throw new Error('Format de réponse invalide')
      }

      setStudents(result)
    } catch {
      setError('Impossible de récupérer la liste des étudiants.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadStudents()
  }, [loadStudents])

  async function executeOperation(operation, message) {
    setSaving(true)

    try {
      await operation()
      toast.success(message)
      await loadStudents()
      return true
    } catch (error) {
      toast.error(getErrorMessage(error))
      return false
    } finally {
      setSaving(false)
    }
  }

  function addStudent(data) {
    return executeOperation(
      () => createStudent(data),
      'Étudiant ajouté avec succès.'
    )
  }

  function editStudent(id, data) {
    return executeOperation(
      () => updateStudent(id, data),
      'Informations mises à jour.'
    )
  }

  function removeStudent(id) {
    return executeOperation(
      () => deleteStudent(id),
      'Étudiant supprimé avec succès.'
    )
  }

  return {
    students,
    loading,
    error,
    saving,
    loadStudents,
    addStudent,
    editStudent,
    removeStudent,
  }
}
