import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import ChartCard from './ui/ChartCard'
import { formatNumber } from '../utils/formatters'

export function Plot({
  title,
  subtitle,
  data,
  x,
  y,
  name,
  max,
  color = '#4f46e5',
  area = false,
}) {
  const Chart = area ? AreaChart : BarChart
  return (
    <ChartCard title={title} subtitle={subtitle}>
      {!data.some((d) => d[y] != null) ? (
        <p className="muted">Aucune donnée disponible.</p>
      ) : (
        <div className="h-56 text-xs">
          <ResponsiveContainer
            width="100%"
            height="100%"
            initialDimension={{ width: 280, height: 224 }}
          >
            <Chart data={data} margin={{ top: 8, right: 12 }}>
              <CartesianGrid
                vertical={false}
                strokeDasharray="4 4"
                stroke="#e2e8f0"
              />
              <XAxis
                dataKey={x}
                tickLine={false}
                axisLine={false}
                tickMargin={9}
                stroke="#64748b"
              />
              <YAxis
                width={36}
                domain={[0, max ?? 'auto']}
                allowDecimals={false}
                axisLine={false}
                tickLine={false}
                stroke="#64748b"
              />
              <Tooltip
                cursor={{ fill: '#f1f5f9' }}
                contentStyle={{ borderRadius: 12 }}
                labelFormatter={(v, p) => p[0]?.payload.chapter_title || v}
                formatter={(v) => [
                  formatNumber(v, y === 'count' ? 0 : 2),
                  name,
                ]}
              />
              {area ? (
                <Area
                  dataKey={y}
                  type="linear"
                  stroke={color}
                  fill={color}
                  fillOpacity={0.1}
                  strokeWidth={3}
                  dot={{ r: 4, fill: color }}
                />
              ) : (
                <Bar
                  dataKey={y}
                  fill={color}
                  radius={[6, 6, 0, 0]}
                  maxBarSize={55}
                />
              )}
            </Chart>
          </ResponsiveContainer>
        </div>
      )}
    </ChartCard>
  )
}

export function Trends({ months, distribution }) {
  const bounds = [0, 5, 10, 12, 14, 16]
  const ranges = distribution.length
    ? bounds.map((min, i) => ({
        range: min + '–' + (bounds[i + 1] ?? 20),
        count: distribution.find((d) => d._id === min)?.count ?? 0,
      }))
    : []
  return (
    <div className="plots">
      <Plot
        title="Évolution mensuelle"
        subtitle="Moyenne des évaluations sur 20"
        data={months.map((m) => ({
          ...m,
          label: new Date(m.month + '-01T12:00:00').toLocaleDateString(
            'fr-FR',
            { month: 'short', year: '2-digit' },
          ),
        }))}
        x="label"
        y="average_score"
        name="Moyenne"
        area
        max={20}
      />
      <Plot
        title="Distribution des notes"
        subtitle="Effectif par tranche · borne supérieure exclue sauf 20"
        data={ranges}
        x="range"
        y="count"
        name="Évaluations"
        color="#0d9488"
      />
    </div>
  )
}
