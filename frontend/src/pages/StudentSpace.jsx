import {
  GraduationCap,
  Target,
  Timer,
  BookCheck,
  TrendingUp,
} from 'lucide-react'
import Report, { Grid } from '../components/ui/Report'
import ChartCard from '../components/ui/ChartCard'
import StatCard from '../components/ui/StatCard'
import Account from '../components/Account'
import { Plot } from '../components/Trends'
import { getPersonalDashboard } from '../api/api'
import {
  formatNumber,
  formatDate,
  formatScore,
  formatPercent,
} from '../utils/formatters'

export default function StudentSpace(account) {
  return (
    <>
      <header className="bg-[#101b33] text-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-5 lg:px-8">
          <div className="flex items-center gap-3">
            <GraduationCap size={42} className="rounded-xl bg-blue-600 p-2" />
            <div>
              <b className="text-xl">EduTrack</b>
              <p className="text-xs text-indigo-200">
                Intelligence pédagogique
              </p>
            </div>
          </div>
          <Account {...account} />
        </div>
      </header>
      <main className="mx-auto max-w-7xl p-5 lg:p-8">
        <Report title="Mon parcours" load={getPersonalDashboard}>
          {({ profile, activities, evaluations, courses }) => {
            const { student, progress, scores } = profile
            const chapters = courses.flatMap((course) =>
              course.chapters
                .toSorted((a, b) => a.order - b.order)
                .map((ch) => ({
                  ...ch,
                  chapter_title: ch.title,
                  courseId: course.course_id,
                  activity: activities.find(
                    (a) => a.chapter_id === ch.chapter_id,
                  ),
                  score: evaluations.find((n) => n.chapter_id === ch.chapter_id)
                    ?.score,
                })),
            )
            return (
              <>
                <div className="rounded-2xl bg-indigo-50 p-6 text-indigo-950">
                  <h2 className="text-xl font-bold">
                    Bonjour {student.first_name} {student.last_name}
                  </h2>
                  <p className="mt-1 text-sm">
                    {student.student_id} · Groupe {student.group} ·{' '}
                    {student.email}
                  </p>
                </div>
                <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
                  <StatCard
                    title="Ma moyenne"
                    value={formatScore(scores.average_score)}
                    icon={Target}
                    color="purple"
                  />
                  <StatCard
                    title="Progression"
                    value={formatPercent(progress.average_progress)}
                    icon={TrendingUp}
                  />
                  <StatCard
                    title="Temps total (min)"
                    value={formatNumber(progress.total_time)}
                    icon={Timer}
                    color="amber"
                  />
                  <StatCard
                    title="Chapitres terminés"
                    value={formatNumber(progress.completed_chapters)}
                    icon={BookCheck}
                    color="green"
                  />
                </div>
                {(!activities.length || !evaluations.length) && (
                  <p className="muted">
                    Votre bilan est incomplet. Les valeurs manquantes sont
                    indiquées par un tiret.
                  </p>
                )}
                <Plot
                  title="Mes résultats par chapitre"
                  subtitle="Dernière note disponible sur 20"
                  data={chapters}
                  x="chapter_id"
                  y="score"
                  name="Note"
                  max={20}
                />
                <ChartCard title="Mes modules et chapitres">
                  {!courses.length && (
                    <p className="muted">Aucun module disponible.</p>
                  )}
                  {courses.map((course) => (
                    <section className="mt-5" key={course.course_id}>
                      <h3 className="font-semibold text-indigo-800">
                        {course.title}
                      </h3>
                      <ul className="divide-y divide-slate-100">
                        {chapters
                          .filter((ch) => ch.courseId === course.course_id)
                          .map((ch) => (
                            <li
                              key={ch.chapter_id}
                              className="grid items-center gap-3 py-4 text-sm sm:grid-cols-[2fr_1fr_6rem]"
                            >
                              <div>
                                <b>
                                  {ch.chapter_id} · {ch.title}
                                </b>
                                <p className="muted">
                                  Temps (min) ·{' '}
                                  {formatNumber(
                                    ch.activity?.time_spent_minutes,
                                  )}{' '}
                                  · Tentatives ·{' '}
                                  {formatNumber(ch.activity?.attempts)}
                                </p>
                              </div>
                              <div>
                                {formatPercent(ch.activity?.progress)}
                                {ch.activity?.progress != null && (
                                  <progress
                                    className="chapter-progress w-full"
                                    aria-label={ch.title}
                                    max={100}
                                    value={ch.activity.progress}
                                  />
                                )}
                              </div>
                              <strong className="sm:text-right">
                                {formatScore(ch.score)}
                              </strong>
                            </li>
                          ))}
                      </ul>
                    </section>
                  ))}
                </ChartCard>
                <ChartCard
                  title="Mes évaluations"
                  subtitle="Seule la dernière évaluation de chaque chapitre est conservée."
                >
                  <Grid headers={['Date', 'Chapitre', 'Note']}>
                    {evaluations
                      .toSorted((a, b) =>
                        String(b.evaluation_date).localeCompare(
                          String(a.evaluation_date),
                        ),
                      )
                      .map((n) => (
                        <tr key={n.chapter_id}>
                          <td>{formatDate(n.evaluation_date)}</td>
                          <td>
                            {chapters.find((c) => c.chapter_id === n.chapter_id)
                              ?.title ?? n.chapter_id}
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
      </main>
    </>
  )
}
