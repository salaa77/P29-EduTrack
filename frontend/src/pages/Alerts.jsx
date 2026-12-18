import { useState } from 'react'
import { Link } from 'react-router-dom'
import Report, { Grid, Metrics } from '../components/ui/Report'
import ChartCard from '../components/ui/ChartCard'
import { getRisk } from '../api/analytics'
import { formatNumber, formatPercent, formatScore } from '../utils/formatters'

const levels = {
  high: 'Élevé',
  moderate: 'Modéré',
  low: 'Faible',
  insufficient_data: 'Données insuffisantes',
}
export default function Alerts() {
  const [level, setLevel] = useState('')
  return (
    <Report title="Risque pédagogique" load={getRisk}>
      {(rows) => (
        <ChartCard
          title="Priorités de suivi"
          subtitle="Ce score heuristique aide à organiser le suivi. Il ne constitue ni un diagnostic ni une prédiction validée par IA."
          action={
            <select
              aria-label="Niveau de risque"
              className="action"
              value={level}
              onChange={(e) => setLevel(e.target.value)}
            >
              <option value="">Tous les niveaux</option>
              {Object.entries(levels).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          }
        >
          <Metrics
            items={Object.fromEntries(
              Object.entries(levels).map(([key, label]) => [
                key === 'insufficient_data'
                  ? label
                  : 'Risque ' + label.toLowerCase(),
                formatNumber(rows.filter((r) => r.risk_level === key).length),
              ]),
            )}
          />
          <details className="mb-5 text-sm leading-6 text-slate-600">
            <summary className="cursor-pointer font-medium text-blue-700">
              Comment le score de risque est-il calculé ?
            </summary>
            <p className="mt-2">
              Score sur 100 = 60 × (1 − moyenne des notes / 20) + 40 × (1 −
              progression moyenne en % / 100). Le résultat est arrondi à deux
              décimales avant classement.
            </p>
            <p>
              Risque faible en dessous de 35, modéré de 35 inclus à 60 exclu,
              élevé à partir de 60. Sans évaluation ou sans activité, les
              données sont insuffisantes pour calculer un score.
            </p>
          </details>
          <Grid
            headers={[
              'Étudiant',
              'Groupe',
              'Moyenne',
              'Progression',
              'Risque / 100',
              'Niveau',
            ]}
          >
            {rows
              .filter((r) => !level || r.risk_level === level)
              .map((r) => (
                <tr key={r.student_id}>
                  <td>
                    <Link
                      className="text-blue-700 hover:underline"
                      to={'/progress?student=' + r.student_id}
                    >
                      {r.first_name} {r.last_name} · {r.student_id}
                    </Link>
                  </td>
                  <td>{r.group}</td>
                  <td>{formatScore(r.average_score)}</td>
                  <td>{formatPercent(r.average_progress)}</td>
                  <td>{formatNumber(r.risk_score, 2)}</td>
                  <td>
                    <span className={'badge ' + r.risk_level}>
                      {levels[r.risk_level] ?? levels.insufficient_data}
                    </span>
                  </td>
                </tr>
              ))}
          </Grid>
        </ChartCard>
      )}
    </Report>
  )
}
