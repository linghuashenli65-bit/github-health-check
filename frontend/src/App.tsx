import { Routes, Route } from 'react-router-dom'
import { useT } from './i18n/useT'
import LanguageSwitcher from './components/LanguageSwitcher'
import HomePage from './pages/HomePage'
import TaskDetailPage from './pages/TaskDetailPage'
import HistoryPage from './pages/HistoryPage'
import ReportPage from './pages/ReportPage'

export default function App() {
  const { t } = useT()

  return (
    <div className="min-h-screen bg-slate-50 text-slate-950">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <a href="/" className="flex items-center gap-3 text-base font-semibold text-slate-950">
            <span className="flex h-9 w-9 items-center justify-center rounded-md bg-emerald-600 text-sm font-bold text-white">
              GH
            </span>
            <span>GitHub Health Check</span>
          </a>
          <nav className="flex items-center gap-2 text-sm text-slate-600">
            <a href="/" className="rounded-md px-3 py-2 hover:bg-slate-100 hover:text-slate-950">{t('nav.home')}</a>
            <a href="/history" className="rounded-md px-3 py-2 hover:bg-slate-100 hover:text-slate-950">{t('nav.history')}</a>
            <LanguageSwitcher />
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/tasks/:id" element={<TaskDetailPage />} />
          <Route path="/tasks/:id/report" element={<ReportPage />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </main>
    </div>
  )
}
