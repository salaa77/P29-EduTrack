import useResource from '../../hooks/useResource'
import LoadingState from './LoadingState'
import ErrorState from './ErrorState'
import { RefreshCw } from 'lucide-react'

export default function Report({ load, id, title, children }) {
  const { data, error, loading, refresh } = useResource(load, id)
  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error} onRetry={refresh} />
  return (
    <div className="mx-auto max-w-[1600px] space-y-6">
      {title && (
        <div className="flex items-center justify-between gap-3">
          <h1 className="text-2xl font-bold tracking-tight lg:text-3xl">
            {title}
          </h1>
          <button className="action" onClick={refresh} aria-label="Actualiser">
            <RefreshCw size={17} />
            <span className="hidden sm:inline">Actualiser</span>
          </button>
        </div>
      )}
      {children(data, refresh)}
    </div>
  )
}

export function Metrics({ items }) {
  return (
    <dl className="metrics">
      {Object.entries(items).map(([key, value]) => (
        <div key={key}>
          <dt>{key}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  )
}

export function Grid({ headers, children }) {
  return children?.length ? (
    <div className="overflow-auto max-h-[65vh]">
      <table className="report">
        <thead>
          <tr>
            {headers.map((h) => (
              <th scope="col" key={h}>
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  ) : (
    <p className="muted">Aucune donnée disponible.</p>
  )
}
