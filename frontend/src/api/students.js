
import api from './api'

// Consulter les etudiants
export const getStudents = async (filters = {}) => {
  const response = await api.get('/students', {
    params: filters,
  })

  return response.data
}

// Consulter un etudiant
export const getStudent = async (studentId) => {
  const response = await api.get(`/students/${studentId}`)
  return response.data
}

// Ajouter un etudiant
export const createStudent = async (data) => {
  const response = await api.post('/students', data)
  return response.data
}

// Modifier un etudiant
export const updateStudent = async (studentId, data) => {
  const response = await api.put(`/students/${studentId}`, data)
  return response.data
}

// Supprimer un etudiant
export const deleteStudent = async (studentId) => {
  const response = await api.delete(`/students/${studentId}`)
  return response.data
}

// Consulter les modules
export const getCourses = async () => {
  const response = await api.get('/courses')
  return response.data
}

// Modifier une activite
export const updateActivity = async (studentId, chapterId, data) => {
  const response = await api.put(
    `/activities/${studentId}/${chapterId}`,
    data
  )

  return response.data
}

// Modifier une evaluation
export const updateEvaluation = async (studentId, chapterId, score) => {
  const response = await api.put(
    `/evaluations/${studentId}/${chapterId}`,
    { score }
  )

  return response.data
}

export async function getAllStudents() {
  const students = []
  const limit = 200
  while (true) {
    const batch = await getStudents({skip: students.length, limit})
    students.push(...batch)
    if (batch.length < limit) return students
  }
}
