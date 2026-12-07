import { useState } from 'react'
import {
  ArrowUpRight,
  BarChart3,
  FileText,
  LayoutDashboard,
  Menu,
  Shirt,
  Sparkles,
  Upload,
  UsersRound,
  X,
} from 'lucide-react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'

const navigation = [
  { label: 'Overview', path: '/', icon: LayoutDashboard, end: true },
  { label: 'Upload data', path: '/upload', icon: Upload },
  { label: 'Feedback', path: '/feedback', icon: FileText },
  { label: 'Analytics', path: '/analytics', icon: BarChart3 },
  { label: 'Reviewer match', path: '/matching', icon: UsersRound },
]

const pageNames: Record<string, string> = {
  '/': 'Overview',
  '/upload': 'Upload data',
  '/feedback': 'Feedback analysis',
  '/analytics': 'Analytics',
  '/matching': 'Reviewer matching',
}

export function AppShell() {
  const [mobileNavOpen, setMobileNavOpen] = useState(false)
  const location = useLocation()
  const pageName = pageNames[location.pathname] ?? 'Workspace'

  return (
    <div className="app-shell">
      {mobileNavOpen ? (
        <button
          className="mobile-backdrop"
          aria-label="Close navigation"
          onClick={() => setMobileNavOpen(false)}
        />
      ) : null}
      <aside className={`sidebar ${mobileNavOpen ? 'sidebar-open' : ''}`}>
        <div className="brand-lockup">
          <div className="brand-mark">
            <Shirt size={19} strokeWidth={2.2} />
          </div>
          <div>
            <span className="brand-name">threadline</span>
            <span className="brand-caption">GARMENT INTELLIGENCE</span>
          </div>
          <button
            className="icon-button mobile-close"
            aria-label="Close navigation"
            onClick={() => setMobileNavOpen(false)}
          >
            <X size={19} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>
        <nav className="primary-nav" aria-label="Main navigation">
          {navigation.map(({ label, path, icon: Icon, end }) => (
            <NavLink
              key={path}
              to={path}
              end={end}
              onClick={() => setMobileNavOpen(false)}
              className={({ isActive }) =>
                `nav-link ${isActive ? 'nav-link-active' : ''}`
              }
            >
              <Icon size={18} strokeWidth={1.9} />
              <span>{label}</span>
              {label === 'Reviewer match' ? (
                <span className="nav-new">NEW</span>
              ) : null}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="insight-card">
            <div className="insight-card-icon">
              <Sparkles size={16} />
            </div>
            <strong>Better feedback, better fits.</strong>
            <p>Turn customer voices into your next best product decision.</p>
            <span className="insight-card-link">
              Made for apparel teams <ArrowUpRight size={13} />
            </span>
          </div>
          <div className="sidebar-user">
            <div className="user-avatar">GI</div>
            <div className="user-details">
              <strong>Product team</strong>
              <span>Workspace owner</span>
            </div>
            <span className="online-dot" title="Workspace active" />
          </div>
        </div>
      </aside>

      <div className="workspace">
        <header className="topbar">
          <div className="topbar-left flex items-center">
            <button
              className="icon-button mobile-menu"
              aria-label="Open navigation"
              onClick={() => setMobileNavOpen(true)}
            >
              <Menu size={20} />
            </button>
            <div className="breadcrumb">
              <span>Workspace</span>
              <span className="breadcrumb-divider">/</span>
              <strong>{pageName}</strong>
            </div>
          </div>
          <div className="topbar-right flex items-center">
            <div className="status-indicator">
              <span className="status-dot" />
              Analysis workspace
            </div>
            <NavLink to="/upload" className="button button-primary button-small">
              <Upload size={15} />
              <span>Upload data</span>
            </NavLink>
          </div>
        </header>
        <main className="main-content">
          <Outlet />
        </main>
        <footer className="app-footer">
          <span>THREADLINE <span className="footer-dot">·</span> GARMENT INTELLIGENCE</span>
          <span>Listen closely. Make better things.</span>
        </footer>
      </div>
    </div>
  )
}
