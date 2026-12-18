import { useState } from 'react'
import {
  GraduationCap,
  Eye,
  EyeOff,
  ArrowRight,
  LoaderCircle,
  BookOpen,
  ChartNoAxesCombined,
} from 'lucide-react'
import { login, errorMessage } from '../api/api'

export default function Login({ onLogin }) {
  const [visible, setVisible] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function submit(event) {
    event.preventDefault()
    if (busy) return
    const form = new FormData(event.currentTarget)
    setError('')
    setBusy(true)
    try {
      onLogin(await login(form.get('email'), form.get('password')))
    } catch (err) {
      const status = err.response?.status
      setError(
        status === 401 || status === 422
          ? 'Adresse e-mail ou mot de passe incorrect.'
          : status === 429
            ? 'Trop de tentatives. Réessayez dans cinq minutes.'
            : errorMessage(err),
      )
    } finally {
      setBusy(false)
    }
  }
  return (
    <main className="grid min-h-dvh place-items-center p-4 sm:p-8">
      <div className="grid w-full max-w-5xl overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-xl shadow-slate-200/60 md:grid-cols-[.95fr_1.05fr]">
        <section className="flex flex-col justify-between gap-12 bg-linear-to-br from-[#101b33] to-[#232959] p-6 text-white sm:p-10 lg:p-14">
          <div className="flex items-center gap-3">
            <GraduationCap className="rounded-xl bg-blue-600 p-2" size={48} />
            <div>
              <h1 className="text-2xl font-bold tracking-tight">EduTrack</h1>
              <p className="text-sm text-indigo-200">
                Intelligence pédagogique
              </p>
            </div>
          </div>
          <div className="hidden space-y-7 md:block">
            <h2 className="text-3xl font-semibold leading-tight tracking-tight">
              Suivre les progrès, chapitre par chapitre.
            </h2>
            <div className="flex gap-4">
              <ChartNoAxesCombined className="shrink-0 text-indigo-300" />
              <div>
                <b>Enseignants</b>
                <p className="mt-1 text-sm leading-6 text-slate-300">
                  Comparez les résultats des groupes et repérez les besoins de
                  suivi.
                </p>
              </div>
            </div>
            <div className="flex gap-4">
              <BookOpen className="shrink-0 text-indigo-300" />
              <div>
                <b>Étudiants</b>
                <p className="mt-1 text-sm leading-6 text-slate-300">
                  Consultez vos modules, vos notes et votre progression
                  personnelle.
                </p>
              </div>
            </div>
          </div>
        </section>
        <form
          onSubmit={submit}
          className="my-auto space-y-6 p-6 sm:p-10 lg:p-16"
        >
          <div>
            <h2 className="text-3xl font-bold tracking-tight">Connexion</h2>
            <p className="mt-2 text-sm text-slate-600">
              Utilisez le compte fourni par votre établissement.
            </p>
          </div>
          <label className="block text-sm font-semibold">
            Adresse e-mail
            <input
              className="action mt-2 w-full py-3"
              type="email"
              name="email"
              autoComplete="username"
              maxLength={254}
              required
            />
          </label>
          <div>
            <label className="text-sm font-semibold" htmlFor="password">
              Mot de passe
            </label>
            <div className="relative mt-2">
              <input
                id="password"
                name="password"
                className="action w-full py-3 pr-12"
                type={visible ? 'text' : 'password'}
                autoComplete="current-password"
                required
                maxLength={1024}
              />
              <button
                type="button"
                className="absolute inset-y-0 right-0 px-3 text-slate-600"
                aria-label={
                  visible
                    ? 'Masquer le mot de passe'
                    : 'Afficher le mot de passe'
                }
                onClick={() => setVisible(!visible)}
              >
                {visible ? <EyeOff size={19} /> : <Eye size={19} />}
              </button>
            </div>
          </div>
          {error && (
            <p
              className="rounded-xl bg-rose-50 p-3 text-sm text-rose-800"
              role="alert"
            >
              {error}
            </p>
          )}
          <button
            disabled={busy}
            className="flex w-full items-center justify-center gap-3 rounded-xl bg-blue-600 p-3 font-semibold text-white transition-colors hover:bg-blue-700 disabled:opacity-60"
          >
            {busy ? (
              <>
                <LoaderCircle className="animate-spin" size={18} />
                Connexion…
              </>
            ) : (
              <>
                Se connecter
                <ArrowRight size={18} />
              </>
            )}
          </button>
        </form>
      </div>
    </main>
  )
}
