import { useSearchParams } from 'react-router-dom'
import Report, { Grid, Metrics } from '../components/ui/Report'
import ChartCard from '../components/ui/ChartCard'
import RecordEditor from '../components/students/RecordEditor'
import { getAllStudents, getCourses } from '../api/students'
import {
  getStudentProgress,
  getStudentChapters,
  getEvaluationHistory,
} from '../api/analytics'
import {
  formatScore,
  formatNumber,
  formatPercent,
  formatDate,
} from '../utils/formatters'

const load = (id) =>
  Promise.all([
    getStudentProgress(id),
    getStudentChapters(id),
    getEvaluationHistory(id),
    getCourses(),
  ])

export default function StudentProgress() {
  const [params, setParams] = useSearchParams()
  const id = params.get('student')
  return (
    <Report load={getAllStudents} title="Dossier étudiant">
      {(students) => (
        <>
          <label className="block text-sm font-medium">
            Étudiant
            <select
              className="action mt-2 w-full"
              value={id ?? ''}
              onChange={(e) =>
                setParams(e.target.value ? { student: e.target.value } : {})
              }
            >
              <option value="">
                {students.length
                  ? 'Choisir un étudiant'
                  : 'Aucun étudiant inscrit'}
              </option>
              {students.map((s) => (
                <option key={s.student_id} value={s.student_id}>
                  {s.student_id} · {s.first_name} {s.last_name} ({s.group})
                </option>
              ))}
            </select>
          </label>
          {id && (
            <Report key={id} load={load} id={encodeURIComponent(id)}>
              {(
                [
                  { student: s, progress: p, scores },
                  activities,
                  notes,
                  courses,
                ],
                refresh,
              ) => {
                const chapters = courses.flatMap((c) =>
                  c.chapters
                    .toSorted((a, b) => a.order - b.order)
                    .map((ch) => ({ ...ch, course: c.title })),
                )
                return (
                  <>
                    <ChartCard
                      title={s.first_name + ' ' + s.last_name}
                      subtitle={[
                        s.student_id,
                        s.group,
                        s.status === 'active' ? 'Actif' : 'Inactif',
                        s.email,
                        'Inscription le ' + formatDate(s.enrollment_date),
                      ].join(' · ')}
                    >
                      <Metrics
                        items={{
                          Moyenne: formatScore(scores.average_score),
                          Progression: formatPercent(p.average_progress),
                          'Temps (min)': formatNumber(p.total_time),
                          Tentatives: formatNumber(p.total_attempts),
                        }}
                      />
                      {(!notes.length || !activities.length) && (
                        <p className="muted">
                          Données insuffisantes pour un bilan complet.
                        </p>
                      )}
                    </ChartCard>
                    <ChartCard
                      title="Progression par chapitre"
                      subtitle="Un tiret indique une donnée non renseignée."
                    >
                      <Grid
                        headers={[
                          'Chapitre',
                          'Progression',
                          'Temps (min)',
                          'Tentatives',
                          'Activité',
                          'Note / 20',
                        ]}
                      >
                        {chapters.map((ch) => {
                          const a = activities.find(
                            (x) => x.chapter_id === ch.chapter_id,
                          )
                          const n = notes.find(
                            (x) => x.chapter_id === ch.chapter_id,
                          )
                          const props = { id, chapter: ch, refresh }
                          return (
                            <tr key={ch.chapter_id}>
                              <td>
                                {ch.title}
                                <div className="muted">{ch.course}</div>
                              </td>
                              <td>
                                {formatPercent(a?.progress)}
                                {a?.progress != null && (
                                  <progress
                                    aria-label={ch.title}
                                    className="chapter-progress"
                                    value={a.progress}
                                    max={100}
                                  />
                                )}
                              </td>
                              <td>{formatNumber(a?.time_spent_minutes)}</td>
                              <td>{formatNumber(a?.attempts)}</td>
                              <td>
                                <RecordEditor {...props} record={a} />
                              </td>
                              <td>
                                <RecordEditor {...props} record={n} grade />
                              </td>
                            </tr>
                          )
                        })}
                      </Grid>
                    </ChartCard>
                    <ChartCard
                      title="Historique des évaluations"
                      subtitle="Seule la dernière note de chaque chapitre est conservée."
                    >
                      <Grid headers={['Date', 'Chapitre', 'Note']}>
                        {notes
                          .toSorted((a, b) =>
                            String(b.evaluation_date).localeCompare(
                              String(a.evaluation_date),
                            ),
                          )
                          .map((n) => (
                            <tr key={n.chapter_id}>
                              <td>{formatDate(n.evaluation_date)}</td>
                              <td>
                                {chapters.find(
                                  (c) => c.chapter_id === n.chapter_id,
                                )?.title ?? n.chapter_id}
                              </td>
                              <td>{formatScore(n.score)}</td>
                            </tr>
                          ))}
                      </Grid>
                    </ChartCard>
                  </>
                )
              }}
            </Report>
          )}
        </>
      )}
    </Report>
  )
}
