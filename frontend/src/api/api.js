import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'X-EduTrack': '1',
    'Content-Type': 'application/json',
  },
})

api.interceptors.response.use(undefined, (error) => {
  if (error.response?.status === 401 && error.config.url !== '/auth/login') {
    window.dispatchEvent(new Event('session-ended'))
  }
  return Promise.reject(error)
})

export const getSession = async () => (await api.get('/auth/me')).data
export const login = async (email, password) =>
  (await api.post('/auth/login', { email, password })).data
export const logout = () => api.post('/auth/logout')
export const getPersonalDashboard = async () =>
  (await api.get('/auth/me/dashboard')).data

export default api

export function errorMessage(error) {
  return (
    {
      400: 'Vérifiez les informations saisies.',
      404: 'Étudiant ou chapitre introuvable.',
      409: 'Cet identifiant ou cette adresse e-mail existe déjà.',
      422: 'Données invalides. Vérifiez les valeurs et leur format.',
      503: 'Service temporairement indisponible. Réessayez plus tard.',
    }[error.response?.status] ||
    'Impossible de terminer la requête. Vérifiez la connexion au serveur.'
  )
}
