import { AlertCircle, RefreshCw } from 'lucide-react'

function ErrorState({ message, onRetry }) {
  return (
    <div
      role="alert"
      className="rounded-2xl border border-red-100
        bg-white px-6 py-16 text-center"
    >
      <div className="mx-auto mb-5 flex h-16 w-16
        items-center justify-center rounded-full bg-red-50">
        <AlertCircle size={30} className="text-red-500" />
      </div>

      <h2 className="text-xl font-semibold text-slate-900">
        Impossible de charger les données
      </h2>

      <p className="mx-auto mt-3 max-w-md text-sm text-slate-500">
        {message || 'Une erreur est survenue. Veuillez réessayer.'}
      </p>

      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-6 inline-flex items-center gap-2
            rounded-lg bg-blue-600 px-5 py-3 text-sm
            font-medium text-white hover:bg-blue-700"
        >
          <RefreshCw size={16} />
          Réessayer
        </button>
      )}
    </div>
  )
}

export default ErrorState