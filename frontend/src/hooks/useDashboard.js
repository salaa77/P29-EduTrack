
import { useEffect, useState } from 'react'

import {
  getOverview,
  getGroupStatistics,
  getChapterStatistics,
  getAtRiskStudents,
  getTopStudents,
  getActivityDistribution,
} from '../api/analytics'

export default function useDashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [lastUpdated, setLastUpdated] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    let active = true

    async function loadDashboard() {
      setLoading(true)
      setError(null)

      try {
        const [
          overview,
          groups,
          chapters,
          atRisk,
          topStudents,
          activities,
        ] = await Promise.all([
          getOverview(),
          getGroupStatistics(),
          getChapterStatistics(),
          getAtRiskStudents(),
          getTopStudents(5),
          getActivityDistribution(),
        ])

        if (!active) return

        setData({
          overview,
          groups,
          chapters,
          atRisk,
          topStudents,
          activities,
        })

        setLastUpdated(new Date())

      } catch {
        if (active) {
          setError(
            'Impossible de récupérer les statistiques. Vérifiez que FastAPI et MongoDB sont démarrés.'
          )
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    loadDashboard()

    return () => {
      active = false
    }
  }, [refreshKey])

  function refresh() {
    setRefreshKey((previous) => previous + 1)
  }

  return {
    data,
    loading,
    error,
    lastUpdated,
    refresh,
  }
}
