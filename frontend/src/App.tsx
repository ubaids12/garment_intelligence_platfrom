import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './components/AppShell'

const DashboardPage = lazy(() =>
  import('./pages/DashboardPage').then((module) => ({ default: module.DashboardPage })),
)
const UploadPage = lazy(() =>
  import('./pages/UploadPage').then((module) => ({ default: module.UploadPage })),
)
const FeedbackPage = lazy(() =>
  import('./pages/FeedbackPage').then((module) => ({ default: module.FeedbackPage })),
)
const AnalyticsPage = lazy(() =>
  import('./pages/AnalyticsPage').then((module) => ({ default: module.AnalyticsPage })),
)
const MatchingPage = lazy(() =>
  import('./pages/MatchingPage').then((module) => ({ default: module.MatchingPage })),
)

function App() {
  return (
    <Suspense fallback={<div className="app-loading">Loading workspace…</div>}>
      <Routes>
        <Route element={<AppShell />}>
          <Route index element={<DashboardPage />} />
          <Route path="upload" element={<UploadPage />} />
          <Route path="feedback" element={<FeedbackPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="matching" element={<MatchingPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}

export default App
