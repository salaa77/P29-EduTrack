
const colors = {
  blue: 'bg-blue-50 text-blue-600',
  purple: 'bg-violet-50 text-violet-600',
  green: 'bg-emerald-50 text-emerald-600',
  cyan: 'bg-cyan-50 text-cyan-600',
  amber: 'bg-amber-50 text-amber-600',
  red: 'bg-red-50 text-red-600',
}

function StatCard({
  title,
  value,
  description,
  icon: Icon,
  color = 'blue',
}) {
  return (
    <article className="rounded-2xl border border-slate-200
      bg-white p-3 sm:p-5 shadow-sm transition-all duration-200
      hover:-translate-y-0.5 hover:shadow-md">

      <div className="flex items-start justify-between gap-3">
        <p className="text-sm font-medium text-slate-500">
          {title}
        </p>

        <div className={`hidden sm:block rounded-xl p-2 ${colors[color] || colors.blue}`}>
          <Icon size={22} strokeWidth={1.8} />
        </div>
      </div>

      <h3 className="mt-3 text-xl sm:text-2xl font-bold
        tracking-tight text-slate-900">
        {value}
      </h3>

      {description && <p className="mt-2 text-xs text-slate-500">
        {description}
      </p>}
    </article>
  )
}

export default StatCard
