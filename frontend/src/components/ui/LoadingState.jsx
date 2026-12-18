function LoadingState() {
  return (
    <div
      role="status"
      aria-label="Chargement des données"
      className="animate-pulse space-y-6"
    >
      <div className="h-10 w-52 rounded-xl bg-slate-200" />

      <div className="grid gap-4 grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }, (_, index) => (
          <div
            key={index}
            className="h-36 rounded-2xl bg-slate-200"
          />
        ))}
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        <div className="h-80 rounded-2xl bg-slate-200" />
        <div className="h-80 rounded-2xl bg-slate-200" />
      </div>
    </div>
  )
}

export default LoadingState