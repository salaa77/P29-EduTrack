import { useState, useRef } from 'react'
import toast from 'react-hot-toast'

import {
  getAllStudents,
  createStudent,
  updateStudent,
  deleteStudent,
} from '../api/students'

import useResource from './useResource'
import { errorMessage } from '../api/api'

export default function useStudents() {
  const {
    data: students = [],
    loading,
    error,
    refresh: loadStudents,
  } = useResource(getAllStudents)
  const [saving, setSaving] = useState(false)
  const lock = useRef(false)
  async function executeOperation(operation, message) {
    if (lock.current) return
    lock.current = true
    setSaving(true)

    try {
      await operation()
      toast.success(message)
      loadStudents()
      return true
    } catch (error) {
      return errorMessage(error)
    } finally {
      lock.current = false
      setSaving(false)
    }
  }

  function addStudent(data) {
    return executeOperation(
      () => createStudent(data),
      'Étudiant ajouté avec succès.',
    )
  }

  function editStudent(id, data) {
    return executeOperation(
      () => updateStudent(id, data),
      'Informations mises à jour.',
    )
  }

  function removeStudent(id) {
    return executeOperation(
      () => deleteStudent(id),
      'Étudiant supprimé avec succès.',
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
