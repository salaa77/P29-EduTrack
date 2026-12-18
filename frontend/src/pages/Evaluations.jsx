import Report, { Metrics } from '../components/ui/Report'
import ChartCard from '../components/ui/ChartCard'
import { Trends } from '../components/Trends'
import { getProfile, getMonthly, getDistribution } from '../api/analytics'
import { formatNumber, formatScore } from '../utils/formatters'

const load = () => Promise.all([getProfile(), getMonthly(), getDistribution()])
export default function Evaluations() {
  return (
    <Report title="Analyse des évaluations" load={load}>
      {([profile, months, distribution]) => {
        const s = profile.summary[0]
        return s ? (
          <>
            <ChartCard
              title="Profil des notes"
              subtitle={formatNumber(s.count) + ' évaluations'}
            >
              <Metrics
                items={{
                  Minimum: formatScore(s.minimum),
                  Moyenne: formatScore(s.average),
                  Maximum: formatScore(s.maximum),
                  'Écart-type': formatNumber(s.standard_deviation, 2),
                }}
              />
              <div className="flex flex-wrap gap-4 font-semibold text-sm">
                {profile.success_failure.map((row) => (
                  <span
                    key={row._id}
                    className={
                      row._id === 'passed'
                        ? 'text-emerald-700'
                        : 'text-rose-700'
                    }
                  >
                    {row.count} {row._id === 'passed' ? 'réussites' : 'échecs'}
                  </span>
                ))}
              </div>
            </ChartCard>
            <Trends months={months} distribution={distribution} />
          </>
        ) : (
          <p>Aucune évaluation enregistrée.</p>
        )
      }}
    </Report>
  )
}
