import Report, { Grid, Metrics } from '../components/ui/Report'
import ChartCard from '../components/ui/ChartCard'
import { getCourses } from '../api/students'
import {
  getPerformance,
  getChapterStatistics,
  getEngagement,
} from '../api/analytics'
import { formatNumber, formatScore, formatPercent } from '../utils/formatters'

const load = () =>
  Promise.all([
    getCourses(),
    getPerformance(),
    getChapterStatistics(),
    getEngagement(),
  ])
export default function Courses() {
  return (
    <Report title="Catalogue des modules" load={load}>
      {([courses, performance, stats, activity]) =>
        courses.length ? (
          courses.map((c) => {
            const result = performance.find((p) => p.course_id === c.course_id)
            const rows = activity.filter(
              (a) => a.course_id === c.course_id && a.average_progress != null,
            )
            // Chaque activité pèse autant, même si les effectifs varient par chapitre.
            const count = rows.reduce((n, a) => n + a.student_count, 0)
            const progress = count
              ? rows.reduce(
                  (n, a) => n + a.student_count * a.average_progress,
                  0,
                ) / count
              : null
            return (
              <ChartCard
                key={c.course_id}
                title={c.title}
                subtitle={c.course_id}
              >
                <Metrics
                  items={{
                    Évaluations: result?.total_evaluations ?? 0,
                    Moyenne: formatScore(result?.average_score),
                    Réussite: formatPercent(result?.pass_rate),
                    'Progression moyenne des activités': formatPercent(progress),
                  }}
                />
                <Grid
                  headers={[
                    'Chapitre',
                    'Évaluations',
                    'Moyenne',
                    'Progression',
                    'Temps moyen (min)',
                    'Tentatives moy.',
                  ]}
                >
                  {c.chapters
                    .toSorted((a, b) => a.order - b.order)
                    .map((ch) => {
                      const s = stats.find(
                        (x) => x.chapter_id === ch.chapter_id,
                      )
                      const a = rows.find((x) => x.chapter_id === ch.chapter_id)
                      return (
                        <tr key={ch.chapter_id}>
                          <td>
                            {ch.chapter_id} · {ch.title}
                          </td>
                          <td>{s?.evaluation_count ?? 0}</td>
                          <td>{formatScore(s?.average_score)}</td>
                          <td>{formatPercent(s?.average_progress)}</td>
                          <td>{formatNumber(a?.average_time, 2)}</td>
                          <td>{formatNumber(a?.average_attempts, 2)}</td>
                        </tr>
                      )
                    })}
                </Grid>
              </ChartCard>
            )
          })
        ) : (
          <p>Aucun module disponible.</p>
        )
      }
    </Report>
  )
}
