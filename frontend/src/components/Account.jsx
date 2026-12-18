import { useState } from 'react'
import { LogOut } from 'lucide-react'
import toast from 'react-hot-toast'
import { logout } from '../api/api'

export default function Account({ user, onLogout }) {
  const [busy, setBusy] = useState(false)
  async function disconnect() {
    if (busy) return
    setBusy(true)
    try {
      await logout()
      onLogout()
    } catch {
      toast.error('Déconnexion impossible. Vérifiez la connexion et réessayez.')
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="flex min-w-0 max-w-full items-center justify-between gap-2 text-white">
      <div className="min-w-0">
        <p className="truncate text-sm font-medium" title={user.email}>
          {user.email}
        </p>
        <p className="text-xs text-indigo-200">
          {user.role === 'teacher' ? 'Enseignant' : 'Étudiant'}
        </p>
      </div>
      <button
        aria-label="Se déconnecter"
        title="Se déconnecter"
        disabled={busy}
        onClick={disconnect}
        className="rounded-lg p-2 transition-colors hover:bg-white/15 disabled:opacity-50"
      >
        <LogOut size={19} />
      </button>
    </div>
  )
}
