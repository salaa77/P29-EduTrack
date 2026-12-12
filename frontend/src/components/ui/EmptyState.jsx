import { Inbox } from 'lucide-react'

function EmptyState({
  title = 'Aucune donnée disponible',
  description = 'Les résultats apparaîtront ici.',
}) {
  return (
    <div className="flex min-h-48 flex-col
      items-center justify-center p-6 text-center">

      <div className="mb-4 rounded-full bg-slate-100 p-4">
        <Inbox size={28} className="text-slate-400" />
      </div>

      <h3 className="font-medium text-slate-700">
        {title}
      </h3>

      <p className="mt-2 text-sm text-slate-400">
        {description}
      </p>
    </div>
  )
}

export default EmptyState