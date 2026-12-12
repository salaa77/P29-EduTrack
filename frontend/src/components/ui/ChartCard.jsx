function ChartCard({
  title,
  subtitle,
  children,
  action,
  className = '',
}) {
  return (
    <section className={`min-w-0 rounded-2xl border
      border-slate-200 bg-white p-5 shadow-sm
      lg:p-6 ${className}`}>

      <div className="mb-6 flex flex-wrap
        items-start justify-between gap-3">

        <div>
          <h3 className="text-base font-semibold text-slate-900">
            {title}
          </h3>

          {subtitle && (
            <p className="mt-1 text-xs text-slate-500">
              {subtitle}
            </p>
          )}
        </div>

        {action}
      </div>

      {children}
    </section>
  )
}

export default ChartCard