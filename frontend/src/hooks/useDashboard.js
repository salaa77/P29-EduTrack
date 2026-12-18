import {
  getOverview,
  getGroupStatistics,
  getChapterStatistics,
  getDistribution,
  getMonthly,
  getEngagement,
} from '../api/analytics'

export default function loadDashboard() {
  return Promise.all([
    getOverview(),
    getGroupStatistics(),
    getChapterStatistics(),
    getDistribution(),
    getMonthly(),
    getEngagement(),
  ])
}
