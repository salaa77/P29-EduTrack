
import {
  Users,
  GraduationCap,
  TrendingUp,
  Target,
  RefreshCw,
  Database,
  AlertTriangle,
  ArrowRight,
  BookOpen,
  ClipboardCheck,
  Trophy,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  ReferenceLine,
} from 'recharts'

import StatCard from '../components/ui/StatCard'
import ChartCard from '../components/ui/ChartCard'
import LoadingState from '../components/ui/LoadingState'
import ErrorState from '../components/ui/ErrorState'
import EmptyState from '../components/ui/EmptyState'

import useDashboard from '../hooks/useDashboard'

import {
  formatNumber,
  formatScore,
  formatPercent,
  getInitials,
} from '../utils/formatters'

const statusConfig = {
  completed: {
    label: 'Terminées',
    color: '#10b981',
  },
  in_progress: {
    label: 'En cours',
    color: '#2563eb',
  },
  not_started: {
    label: 'Non commencées',
    color: '#cbd5e1',
  },
}

const tooltipStyle = {
  borderRadius: '12px',
  border: '1px solid #e2e8f0',
  fontSize: '12px',
  boxShadow: '0 4px 12px rgba(15,23,42,0.08)',
}

function Dashboard() {
  const {
    data,
    loading,
    error,
    lastUpdated,
    refresh,
  } = useDashboard()

  if (loading) return <LoadingState />

  if (error || !data) {
    return (
      <ErrorState
        message={error}
        onRetry={refresh}
      />
    )
  }

  const {
    overview,
    groups,
    chapters,
    atRisk,
    topStudents,
    activities,
  } = data

  const groupData = [...groups].sort(
    (a, b) => a.group.localeCompare(b.group)
  )

  const chapterData = [...chapters].sort(
    (a, b) => a.chapter_id.localeCompare(b.chapter_id)
  )

  const activityData = activities.map((activity) => ({
    name: statusConfig[activity.status]?.label || activity.status,
    value: activity.count,
    color: statusConfig[activity.status]?.color || '#94a3b8',
  }))

  const riskCount = atRisk.length

  const riskRate = overview.total_students > 0
    ? (riskCount / overview.total_students) * 100
    : 0

  const hardestChapter = [...chapters]
    .filter((chapter) => chapter.average_score != null)
    .sort((a, b) => a.average_score - b.average_score)[0]

  return (
    <div className="mx-auto max-w-[1600px] space-y-7">

      {/* En-tete de la page */}
      <div className="flex flex-wrap items-center
        justify-between gap-4">

        <div>
          <h1 className="text-2xl font-bold
            tracking-tight text-slate-900 lg:text-3xl">
            Vue d'ensemble
          </h1>

          <p className="mt-1.5 text-sm text-slate-500">
            Pilotage et analyse des performances pédagogiques
          </p>
        </div>

        <button
          onClick={refresh}
          className="flex items-center gap-2 rounded-xl
            border border-slate-200 bg-white px-4 py-2.5
            text-sm font-medium text-slate-600 shadow-sm
            hover:border-blue-300 hover:text-blue-600"
        >
          <RefreshCw size={16} />
          Actualiser
        </button>
      </div>

      {/* Banniere principale */}
      <section className="relative overflow-hidden rounded-2xl
        bg-[#101b33] px-7 py-8 text-white lg:px-9">

        <div className="pointer-events-none absolute
          -right-20 -top-32 h-80 w-80 rounded-full
          border-[45px] border-white/5" />

        <div className="relative max-w-2xl">
          <p className="text-xs font-semibold
            tracking-[0.18em] text-blue-300">
            EDUTRACK ANALYTICS
          </p>

          <h2 className="mt-3 text-2xl font-bold lg:text-3xl">
            Pilotage pédagogique
          </h2>

          <p className="mt-3 text-sm leading-relaxed
            text-slate-300">
            Analysez les performances des étudiants,
            suivez leur progression et identifiez
            les besoins d'accompagnement pédagogique.
          </p>

          <div className="mt-5 flex flex-wrap
            items-center gap-3 text-xs">

            <span className="flex items-center gap-2
              rounded-full bg-emerald-400/10
              px-3 py-2 text-emerald-300">
              <Database size={14} />
              Données synchronisées
            </span>

            {lastUpdated && (
              <span className="text-slate-400">
                Actualisé à {lastUpdated.toLocaleTimeString('fr-FR')}
              </span>
            )}
          </div>
        </div>
      </section>

      {/* Indicateurs principaux */}
      <div className="grid grid-cols-1 gap-5
        sm:grid-cols-2 xl:grid-cols-4">

        <StatCard
          title="Étudiants inscrits"
          value={formatNumber(overview.total_students)}
          description={`${groups.length} groupes pédagogiques`}
          icon={Users}
          color="blue"
        />

        <StatCard
          title="Moyenne générale"
          value={formatScore(overview.average_score)}
          description={`${overview.total_evaluations} évaluations enregistrées`}
          icon={GraduationCap}
          color="purple"
        />

        <StatCard
          title="Progression moyenne"
          value={formatPercent(overview.average_progress)}
          description={`${chapters.length} chapitres de formation`}
          icon={TrendingUp}
          color="green"
        />

        <StatCard
          title="Taux de réussite"
          value={formatPercent(overview.pass_rate)}
          description="Évaluations avec une note ≥ 10/20"
          icon={Target}
          color="cyan"
        />
      </div>

      {/* Graphiques principaux */}
      <div className="grid gap-6 xl:grid-cols-3">

        <ChartCard
          title="Performances par groupe"
          subtitle="Comparaison des moyennes générales sur 20"
          className="xl:col-span-2"
        >
          {groupData.length === 0 ? (
            <EmptyState />
          ) : (
            <div className="h-[290px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={groupData}
                  margin={{ top: 10, right: 10, left: -15, bottom: 0 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    vertical={false}
                    stroke="#e2e8f0"
                  />

                  <XAxis
                    dataKey="group"
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: '#64748b', fontSize: 12 }}
                  />

                  <YAxis
                    domain={[0, 20]}
                    ticks={[0, 5, 10, 15, 20]}
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: '#64748b', fontSize: 11 }}
                  />

                  <Tooltip
                    contentStyle={tooltipStyle}
                    cursor={{ fill: '#f8fafc' }}
                    formatter={(value) => [
                      formatScore(value),
                      'Moyenne',
                    ]}
                  />

                  <ReferenceLine
                    y={10}
                    stroke="#d97706"
                    strokeDasharray="5 5"
                  />

                  <Bar
                    dataKey="average_score"
                    radius={[7, 7, 0, 0]}
                    maxBarSize={55}
                  >
                    {groupData.map((group) => (
                      <Cell
                        key={group.group}
                        fill={group.average_score >= 10
                          ? '#2563eb'
                          : '#f59e0b'}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="mt-3 flex items-center
            justify-center gap-2 text-xs text-slate-500">
            <span className="w-5 border-t-2
              border-dashed border-amber-500" />
            Seuil de réussite : 10/20
          </div>
        </ChartCard>

        <ChartCard
          title="État des activités"
          subtitle="Répartition selon leur avancement"
        >
          {activityData.length === 0 ? (
            <EmptyState />
          ) : (
            <>
              <div className="relative h-[220px]">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={activityData}
                      dataKey="value"
                      nameKey="name"
                      innerRadius="65%"
                      outerRadius="85%"
                      paddingAngle={2}
                      stroke="none"
                    >
                      {activityData.map((entry) => (
                        <Cell
                          key={entry.name}
                          fill={entry.color}
                        />
                      ))}
                    </Pie>

                    <Tooltip contentStyle={tooltipStyle} />
                  </PieChart>
                </ResponsiveContainer>

                <div className="pointer-events-none absolute
                  inset-0 flex flex-col items-center
                  justify-center">
                  <span className="text-3xl font-bold text-slate-900">
                    {formatNumber(overview.total_activities)}
                  </span>

                  <span className="text-xs text-slate-500">
                    Activités
                  </span>
                </div>
              </div>

              <div className="space-y-3">
                {activityData.map((activity) => (
                  <div
                    key={activity.name}
                    className="flex items-center justify-between"
                  >
                    <div className="flex items-center gap-2">
                      <span
                        className="h-2.5 w-2.5 rounded-full"
                        style={{ backgroundColor: activity.color }}
                      />

                      <span className="text-xs text-slate-600">
                        {activity.name}
                      </span>
                    </div>

                    <span className="text-sm font-semibold">
                      {activity.value}
                    </span>
                  </div>
                ))}
              </div>
            </>
          )}
        </ChartCard>
      </div>

      {/* Analyse des chapitres et alertes */}
      <div className="grid gap-6 xl:grid-cols-3">

        <ChartCard
          title="Analyse des chapitres"
          subtitle="Moyenne des évaluations par contenu pédagogique"
          className="xl:col-span-2"
          action={
            <Link
              to="/courses"
              className="flex items-center gap-1
                text-xs font-medium text-blue-600"
            >
              Voir les détails
              <ArrowRight size={14} />
            </Link>
          }
        >
          {chapterData.length === 0 ? (
            <EmptyState />
          ) : (
            <div className="space-y-5">
              {chapterData.map((chapter) => (
                <div key={chapter.chapter_id}>
                  <div className="mb-2 flex items-center
                    justify-between gap-3">

                    <div className="flex items-center gap-2">
                      <span className="rounded bg-slate-100
                        px-2 py-1 text-[10px] font-medium
                        text-slate-500">
                        {chapter.chapter_id}
                      </span>

                      <span className="text-sm font-medium
                        text-slate-700">
                        {chapter.chapter_title}
                      </span>
                    </div>

                    <span className={`whitespace-nowrap text-sm
                      font-semibold ${
                        chapter.average_score == null
                          ? 'text-slate-400'
                          : chapter.average_score >= 10
                            ? 'text-blue-600'
                            : 'text-amber-600'
                      }`}>
                      {formatScore(chapter.average_score)}
                    </span>
                  </div>

                  <div className="h-2.5 overflow-hidden
                    rounded-full bg-slate-100">
                    <div
                      className={`h-full rounded-full
                        transition-all duration-500 ${
                          chapter.average_score >= 10
                            ? 'bg-blue-500'
                            : 'bg-amber-500'
                        }`}
                      style={{
                        width: `${Math.max(0, Math.min(
                          100,
                          (chapter.average_score ?? 0) / 20 * 100
                        ))}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </ChartCard>

        <div className="space-y-5">

          <section className="rounded-2xl border
            border-amber-200 bg-white p-6 shadow-sm">

            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-amber-50 p-3">
                <AlertTriangle
                  size={22}
                  className="text-amber-600"
                />
              </div>

              <h3 className="font-semibold text-slate-900">
                Alertes pédagogiques
              </h3>
            </div>

            <p className="mt-5 text-4xl font-bold text-amber-600">
              {riskCount}
            </p>

            <p className="mt-2 text-sm text-slate-500">
              Étudiants nécessitant un accompagnement
            </p>

            <div className="mt-5 h-2.5 overflow-hidden
              rounded-full bg-amber-50">
              <div
                className="h-full rounded-full bg-amber-500"
                style={{ width: `${Math.min(100, riskRate)}%` }}
              />
            </div>

            <p className="mt-2 text-xs text-slate-500">
              {formatPercent(riskRate)} des étudiants
            </p>

            <p className="mt-3 text-xs leading-relaxed
              text-slate-400">
              Moyenne inférieure à 10/20 ou progression
              moyenne inférieure à 50 %.
            </p>

            <Link
              to="/alerts"
              className="mt-5 flex items-center justify-center
                gap-2 rounded-xl bg-amber-50 px-4 py-3
                text-sm font-medium text-amber-700
                hover:bg-amber-100"
            >
              Consulter les alertes
              <ArrowRight size={16} />
            </Link>
          </section>

          {hardestChapter && (
            <section className="rounded-2xl border
              border-slate-200 bg-white p-5 shadow-sm">

              <div className="flex items-center gap-2">
                <BookOpen size={18} className="text-blue-600" />

                <h3 className="text-sm font-semibold">
                  Chapitre à surveiller
                </h3>
              </div>

              <p className="mt-4 text-sm font-medium text-slate-700">
                {hardestChapter.chapter_title}
              </p>

              <p className="mt-2 text-2xl font-bold text-slate-900">
                {formatScore(hardestChapter.average_score)}
              </p>

              <p className="mt-2 text-xs text-slate-400">
                Moyenne la plus faible parmi les chapitres évalués.
              </p>
            </section>
          )}
        </div>
      </div>

      {/* Classement des etudiants */}
      <ChartCard
        title="Meilleurs étudiants"
        subtitle="Les cinq meilleures moyennes générales"
        action={
          <Trophy size={22} className="text-amber-500" />
        }
      >
        {topStudents.length === 0 ? (
          <EmptyState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[620px] text-left">

              <thead className="border-b border-slate-200
                bg-slate-50 text-xs font-medium text-slate-500">
                <tr>
                  <th className="px-4 py-3">Rang</th>
                  <th className="px-4 py-3">Étudiant</th>
                  <th className="px-4 py-3">Groupe</th>
                  <th className="px-4 py-3">Moyenne</th>
                  <th className="px-4 py-3">Progression</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {topStudents.map((student, index) => (
                  <tr
                    key={student.student_id}
                    className="transition-colors hover:bg-slate-50"
                  >
                    <td className="px-4 py-4">
                      <span className={`inline-flex h-7 w-7
                        items-center justify-center rounded-lg
                        text-xs font-bold ${
                          index === 0
                            ? 'bg-amber-100 text-amber-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}>
                        {index + 1}
                      </span>
                    </td>

                    <td className="px-4 py-4">
                      <div className="flex items-center gap-3">

                        <div className="flex h-10 w-10
                          shrink-0 items-center justify-center
                          rounded-full bg-blue-50 text-sm
                          font-semibold text-blue-600">
                          {getInitials(
                            student.first_name,
                            student.last_name
                          )}
                        </div>

                        <div>
                          <p className="text-sm font-medium text-slate-800">
                            {student.first_name} {student.last_name}
                          </p>

                          <p className="text-xs text-slate-400">
                            {student.student_id}
                          </p>
                        </div>
                      </div>
                    </td>

                    <td className="px-4 py-4">
                      <span className="rounded-md bg-slate-100
                        px-2.5 py-1 text-xs text-slate-600">
                        {student.group}
                      </span>
                    </td>

                    <td className="px-4 py-4 text-sm
                      font-semibold text-emerald-600">
                      {formatScore(student.average_score)}
                    </td>

                    <td className="px-4 py-4">
                      <div className="flex items-center gap-3">
                        <div className="h-2 w-20 overflow-hidden
                          rounded-full bg-slate-100">
                          <div
                            className="h-full rounded-full bg-emerald-500"
                            style={{
                              width: `${Math.max(0, Math.min(
                                100,
                                student.average_progress ?? 0
                              ))}%`,
                            }}
                          />
                        </div>

                        <span className="text-xs text-slate-600">
                          {formatPercent(student.average_progress)}
                        </span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </ChartCard>

      {/* Indicateurs complementaires */}
      <div className="grid gap-5 md:grid-cols-3">

        <StatCard
          title="Modules de formation"
          value={formatNumber(overview.total_courses)}
          description={`${chapters.length} chapitres disponibles`}
          icon={BookOpen}
          color="blue"
        />

        <StatCard
          title="Évaluations enregistrées"
          value={formatNumber(overview.total_evaluations)}
          description="Résultats pédagogiques disponibles"
          icon={ClipboardCheck}
          color="purple"
        />

        <StatCard
          title="Activités terminées"
          value={formatNumber(overview.completed_activities)}
          description={`Sur ${overview.total_activities} activités enregistrées`}
          icon={Target}
          color="green"
        />

      </div>
    </div>
  )
}

export default Dashboard
