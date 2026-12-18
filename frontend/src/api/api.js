import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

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
