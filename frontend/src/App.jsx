

import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import { Toaster } from 'react-hot-toast'

import MainLayout from './layouts/MainLayout'
import Dashboard from './pages/Dashboard'
import Students from './pages/Students'
import StudentProgress from './pages/StudentProgress'
import Courses from './pages/Courses'
import Evaluations from './pages/Evaluations'
import Alerts from './pages/Alerts'
import StudentSpace from './pages/StudentSpace'

function App() {
  return (
    <BrowserRouter>

    
  <Toaster
  position="top-right"
  toastOptions={{
    duration: 4000,
    style: {
      borderRadius: '12px',
      fontSize: '14px',
      padding: '14px',
    },
  }}
/>
      <Routes>

        <Route path="/" element={<MainLayout />}>

          <Route index element={<Dashboard />} />

          <Route
            path="students"
            element={<Students />}
          />

          <Route
            path="progress"
            element={<StudentProgress />}
          />

          <Route
            path="courses"
            element={<Courses />}
          />

          <Route
            path="evaluations"
            element={<Evaluations />}
          />

          <Route
            path="alerts"
            element={<Alerts />}
          />

          <Route
            path="student-space"
            element={<StudentSpace />}
          />

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />

        </Route>

      </Routes>
    </BrowserRouter>
  )
}

export default App
