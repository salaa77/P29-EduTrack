import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import toast, { Toaster } from 'react-hot-toast'
import LoadingState from './components/ui/LoadingState'
import ErrorState from './components/ui/ErrorState'
import MainLayout from './layouts/MainLayout'
import Students from './pages/Students'
import StudentProgress from './pages/StudentProgress'
import Courses from './pages/Courses'
import Alerts from './pages/Alerts'
import Login from './pages/Login'
import { getSession, errorMessage } from './api/api'

const Dashboard = lazy(() => import('./pages/Dashboard'))
const Evaluations = lazy(() => import('./pages/Evaluations'))
const StudentSpace = lazy(() => import('./pages/StudentSpace'))

function App() {
  const [user, setUser] = useState(undefined)
  const [error, setError] = useState('')
  const accountChannel = useRef(null)
  useEffect(() => {
    let active = true
    const ended = () => {
      toast.remove()
      setUser(null)
    }
    const changed = () => window.location.reload()
    const channel = new BroadcastChannel('edutrack-account')
    accountChannel.current = channel
    channel.onmessage = changed
    window.addEventListener('session-ended', ended)
    getSession()
      .then((data) => {
        if (active) setUser(data)
      })
      .catch((err) => {
        if (active && err.response?.status !== 401) setError(errorMessage(err))
      })
    return () => {
      active = false
      window.removeEventListener('session-ended', ended)
      channel.close()
    }
  }, [])
  function changeAccount(account) {
    toast.remove()
    setUser(account)
    accountChannel.current.postMessage('changed')
  }
  if (error)
    return (
      <ErrorState message={error} onRetry={() => window.location.reload()} />
    )
  if (user === undefined)
    return (
      <div className="p-8">
        <LoadingState />
      </div>
    )
  const account = { user, onLogout: () => changeAccount(null) }
  return (
    <BrowserRouter>
      <Toaster position="top-right" />
      <Suspense fallback={<LoadingState />}>
        <Routes>
          {!user ? (
            <>
              <Route
                path="/login"
                element={<Login onLogin={changeAccount} />}
              />
              <Route path="*" element={<Navigate to="/login" replace />} />
            </>
          ) : user.role === 'student' ? (
            <>
              <Route
                path="/student-space"
                element={<StudentSpace {...account} />}
              />
              <Route
                path="*"
                element={<Navigate to="/student-space" replace />}
              />
            </>
          ) : user.role === 'teacher' ? (
            <Route path="/" element={<MainLayout {...account} />}>
              <Route index element={<Dashboard />} />
              <Route path="students" element={<Students />} />
              <Route path="progress" element={<StudentProgress />} />
              <Route path="courses" element={<Courses />} />
              <Route path="evaluations" element={<Evaluations />} />
              <Route path="alerts" element={<Alerts />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          ) : (
            <Route path="*" element={<p>Compte non autorisé.</p>} />
          )}
        </Routes>
      </Suspense>
    </BrowserRouter>
  )
}
export default App
