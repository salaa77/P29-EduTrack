
import api from './api'

// Indicateurs generaux
export const getOverview = async () => {
  const response = await api.get('/analytics/overview')
  return response.data
}

// Statistiques par groupe
export const getGroupStatistics = async () => {
  const response = await api.get('/analytics/groups')
  return response.data
}

// Statistiques des chapitres
export const getChapterStatistics = async () => {
  const response = await api.get('/analytics/chapters')
  return response.data
}

// Etudiants en difficulte
export const getAtRiskStudents = async (
  scoreThreshold = 10,
  progressThreshold = 50
) => {
  const response = await api.get('/analytics/at-risk', {
    params: {
      score_threshold: scoreThreshold,
      progress_threshold: progressThreshold,
    },
  })

  return response.data
}

// Classement des etudiants
export const getTopStudents = async (limit = 5) => {
  const response = await api.get('/analytics/top-students', {
    params: { limit },
  })

  return response.data
}

// Distribution des activites
export const getActivityDistribution = async () => {
  const response = await api.get('/analytics/activity-distribution')
  return response.data
}

// Suivi individuel
export const getStudentProgress = async (studentId) => {
  const response = await api.get(`/analytics/students/${studentId}`)
  return response.data
}

// Progression par chapitre
export const getStudentChapters = async (studentId) => {
  const response = await api.get(
    `/analytics/students/${studentId}/chapters`
  )

  return response.data
}

// Historique des evaluations
export const getEvaluationHistory = async (studentId) => {
  const response = await api.get(
    `/analytics/students/${studentId}/evaluations`
  )

  return response.data
}

const advanced = async path => (await api.get('/analytics/advanced/' + path)).data
export const getDistribution = () => advanced('score-distribution')
export const getPerformance = () => advanced('course-performance')
export const getEngagement = () => advanced('engagement')
export const getMonthly = () => advanced('monthly-performance')
export const getRisk = () => advanced('student-risk')
export const getProfile = () => advanced('evaluation-profile')
