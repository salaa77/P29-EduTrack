import { Link } from 'react-router-dom'
import { Grid } from '../components/ui/Report'
import ChartCard from '../components/ui/ChartCard'
import {
  getTopStudents,
  getAtRiskStudents,
  getActivityDistribution,
} from '../api/analytics'
import {
  Users,
  BookOpen,
  ClipboardCheck,
  Activity,
  GraduationCap,
  Target,
  TrendingUp,
  CheckCheck,
} from 'lucide-react'
import Report from '../components/ui/Report'
import StatCard from '../components/ui/StatCard'
import { Plot, Trends } from '../components/Trends'
import loadDashboard from '../hooks/useDashboard'
import { formatScore, formatPercent, formatNumber } from '../utils/formatters'

const loadHighlights = () =>
  Promise.all([
    getTopStudents(),
    getAtRiskStudents(),
    getActivityDistribution(),
  ])
const statuses = {
  completed: 'Terminées',
  not_started: 'Non commencées',
  in_progress: 'En cours',
}

function Highlights() {
  return (
    <Report load={loadHighlights}>
      {([top, flagged, activity]) => (
        <div className="plots">
          <ChartCard
            title="Meilleures moyennes"
            subtitle="Sélectionnez un étudiant pour consulter son dossier."
          >
            <Grid headers={['Étudiant', 'Groupe', 'Moyenne']}>
              {top.map((s) => (
                <tr key={s.student_id}>
                  <td>
                    <Link
                      className="text-blue-700 hover:underline"
                      to={'/progress?student=' + s.student_id}
                    >
                      {s.first_name} {s.last_name}
                    </Link>
                  </td>
                  <td>{s.group}</td>
                  <td>{formatScore(s.average_score)}</td>
                </tr>
              ))}
            </Grid>
          </ChartCard>
          <ChartCard title="Suivi des activités">
            {activity.map((a) => (
              <div
                key={a.status}
                className="flex justify-between border-b border-slate-100 py-3 text-sm"
              >
                <span>{statuses[a.status]}</span>
                <strong>{formatNumber(a.count)}</strong>
              </div>
            ))}
            {!activity.length && (
              <p className="muted">Aucune activité enregistrée.</p>
            )}
            <div className="mt-5 rounded-xl bg-amber-50 p-4 text-sm text-amber-950">
              <b>Seuils de vigilance · {flagged.length} étudiant(s)</b>
              <p className="mt-1">
                Moyenne inférieure à 10/20 ou progression inférieure à 50 %.
              </p>
            </div>
            <Link
              to="/alerts"
              className="mt-4 inline-block text-sm font-semibold text-blue-700"
            >
              Consulter les scores de risque →
            </Link>
          </ChartCard>
        </div>
      )}
    </Report>
  )
}

export default function Dashboard() {
  return (
    <Report load={loadDashboard} title="Vue d’ensemble">
      {([o, groups, chapters, distribution, months, activity]) => {
        const counts = [
          ['Étudiants', o.total_students, Users],
          ['Modules', o.total_courses, BookOpen],
          ['Activités', o.total_activities, Activity],
          ['Évaluations', o.total_evaluations, ClipboardCheck],
        ]
        const ordered = chapters.toSorted((a, b) =>
          a.chapter_id.localeCompare(b.chapter_id),
        )
        return (
          <>
            <div className="grid grid-cols-2 gap-5 rounded-2xl bg-[#132342] p-6 text-white md:grid-cols-4">
              {counts.map(([label, n, Icon]) => (
                <div
                  key={label}
                  className="flex items-center gap-3 md:justify-center"
                >
                  <Icon size={23} className="hidden text-indigo-300 sm:block" />
                  <div>
                    <div className="text-xs text-slate-300">{label}</div>
                    <b className="text-2xl">{formatNumber(n)}</b>
                  </div>
                </div>
              ))}
            </div>
            <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
              <StatCard
                title="Moyenne générale"
                value={formatScore(
                  o.total_evaluations ? o.average_score : null,
                )}
                icon={GraduationCap}
                color="purple"
              />
              <StatCard
                title="Taux de réussite"
                description="Part des évaluations avec une note ≥ 10/20"
                value={formatPercent(o.total_evaluations ? o.pass_rate : null)}
                icon={Target}
                color="green"
              />
              <StatCard
                title="Progression moyenne"
                value={formatPercent(
                  o.total_activities ? o.average_progress : null,
                )}
                icon={TrendingUp}
              />
              <StatCard
                title="Activités terminées"
                value={formatNumber(o.completed_activities)}
                icon={CheckCheck}
                color="amber"
              />
            </div>
            <Trends months={months} distribution={distribution} />
            <div className="plots">
              <Plot
                title="Résultats par groupe"
                subtitle="Taux de réussite (%)"
                data={groups.toSorted((a, b) => a.group.localeCompare(b.group))}
                x="group"
                y="pass_rate"
                name="Réussite (%)"
                max={100}
              />
              <Plot
                title="Performance par chapitre"
                subtitle="Note moyenne sur 20"
                data={ordered}
                x="chapter_id"
                y="average_score"
                name="Moyenne"
                max={20}
                color="#0284c7"
              />
            </div>
            <Plot
              title="Engagement pédagogique"
              subtitle="Temps moyen par chapitre en minutes"
              data={ordered.map((c) => ({
                ...c,
                average_time: activity.find(
                  (a) => a.chapter_id === c.chapter_id,
                )?.average_time,
              }))}
              x="chapter_id"
              y="average_time"
              name="Temps (min)"
              color="#0d9488"
            />
            <Highlights />
          </>
        )
      }}
    </Report>
  )
}
