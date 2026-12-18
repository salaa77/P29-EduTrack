import { useState } from 'react'
import { Outlet } from 'react-router-dom'

import Sidebar from '../components/Sidebar'
import Navbar from '../components/Navbar'

function MainLayout(account) {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen bg-[#f5f7fb]">
      <Sidebar
        account={account}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <div className="min-h-screen lg:ml-64">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />

        <main className="p-5 lg:p-8">
          <Outlet />
        </main>

        <footer
          className="px-8 py-5 text-center
          text-xs text-slate-500"
        >
          EduTrack © {new Date().getFullYear()} — Plateforme de suivi
          pédagogique
        </footer>
      </div>
    </div>
  )
}

export default MainLayout
