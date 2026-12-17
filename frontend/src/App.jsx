import { lazy, Suspense, useEffect } from 'react'
import { Link, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import {
  Bookmark,
  CircleUserRound,
  Compass,
  House,
  Languages,
  ListChecks,
  Moon,
  Sun,
} from 'lucide-react'
import ChatWidget from './components/ChatWidget'
import { CompareTray } from './components/common'
import { useApp } from './services/context'
import Home from './pages/Home'
import Discover, { Wizard } from './pages/Discover'
import Detail, { Compare } from './pages/Detail'
import { Account, Privacy, Saved, Tracker } from './pages/Workspace'
const States = lazy(() => import('./pages/States'))
const Admin = lazy(() => import('./pages/Admin'))

function Navigation() {
  const { t, local, lang, setLang, mode, setMode, session, meta, tx } = useApp()
  const main = [
    ['/find', 'find', Compass],
    ['/saved', 'saved', Bookmark],
    ['/tracker', 'tracker', ListChecks],
  ]
  return (
    <>
      <header className="site-header">
        <div className="wide navigation">
          <Link to="/" className="brand">
            <img src="/compass.svg" alt="" width="42" height="42" />
            <span>
              Scheme<strong>Sathi</strong>
            </span>
          </Link>
          <nav className="desktop-nav" aria-label={local('Main navigation', 'मुख्य नेविगेशन')}>
            {main.map(([url, key]) => (
              <NavLink key={url} to={url}>
                {t(key)}
              </NavLink>
            ))}
            <details className="mega">
              <summary>{local('Browse', 'देखें')}</summary>
              <div>
                {Object.entries(meta.categories).map(([key, label]) => (
                  <Link
                    key={key}
                    to={`/find?category=${key}`}
                    onClick={(event) => {
                      event.currentTarget.closest('details').open = false
                    }}
                  >
                    {tx(label)}
                  </Link>
                ))}
                <Link
                  to="/states"
                  onClick={(event) => {
                    event.currentTarget.closest('details').open = false
                  }}
                >
                  {local('Browse by state', 'राज्य के अनुसार देखें')}
                </Link>
              </div>
            </details>
          </nav>
          <div className="row nav-actions">
            <button
              className="icon-button"
              onClick={() => setLang(lang === 'hi' ? 'en' : 'hi')}
              aria-label={local('Switch to Hindi', 'अंग्रेज़ी चुनें')}
            >
              <Languages size={18} />
              <span>{local('हिन्दी', 'EN')}</span>
            </button>
            <button
              className="icon-button"
              onClick={() => setMode(mode === 'light' ? 'dark' : mode === 'dark' ? 'contrast' : 'light')}
              aria-label={local('Change appearance', 'दिखावट बदलें')}
              title={local('Cycle light, dark and high contrast', 'हल्का, गहरा और उच्च कंट्रास्ट बदलें')}
            >
              {mode === 'light' ? <Moon size={18} /> : <Sun size={18} />}
            </button>
            <Link to="/account" className="button outline account-link">
              <CircleUserRound size={18} />
              {t(session ? 'profile' : 'login')}
            </Link>
          </div>
        </div>
      </header>
      <nav className="mobile-nav" aria-label={local('Mobile navigation', 'मोबाइल नेविगेशन')}>
        {[['/', 'home', House], ...main, ['/account', 'profile', CircleUserRound]].map(
          ([url, key, Icon]) => (
            <NavLink key={url} to={url} end>
              <Icon size={20} />
              {t(key)}
            </NavLink>
          ),
        )}
      </nav>
    </>
  )
}

export default function App() {
  const { t, local, notice, usingCachedCatalog } = useApp()
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])
  return (
    <>
      <a className="skip-link" href="#main-content">
        {local('Skip to content', 'मुख्य सामग्री पर जाएँ')}
      </a>
      <Navigation />
      <div id="main-content">
        {usingCachedCatalog && (
          <p className="wide panel mt-4" role="status">
            {local(
              'Showing your last loaded catalog. Current dates and live matches require a connection.',
              'पिछली बार लोड की गई सूची दिखाई जा रही है। वर्तमान तिथियों और लाइव मिलान के लिए कनेक्शन चाहिए।',
            )}
          </p>
        )}
        <Routes>
          <Route
            path="/"
            element={
              <main>
                <Home />
              </main>
            }
          />
          <Route path="/find" element={<Discover />} />
          <Route
            path="/states/:slug?"
            element={
              <Suspense
                fallback={
                  <div className="skeleton" role="status">
                    {t('loading')}
                  </div>
                }
              >
                <States />
              </Suspense>
            }
          />
          <Route path="/wizard" element={<Wizard />} />
          <Route path="/schemes/:id" element={<SchemeRoute />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/saved" element={<Saved />} />
          <Route path="/tracker" element={<Tracker />} />
          <Route path="/account" element={<Account />} />
          <Route path="/privacy" element={<Privacy />} />
          <Route
            path="/admin"
            element={
              <Suspense
                fallback={
                  <div className="skeleton" role="status">
                    {t('loading')}
                  </div>
                }
              >
                <Admin />
              </Suspense>
            }
          />
          <Route
            path="*"
            element={
              <main className="wide page empty">
                <h1>{local('Page not found', 'पृष्ठ नहीं मिला')}</h1>
                <Link to="/">{t('home')}</Link>
              </main>
            }
          />
        </Routes>
      </div>
      <footer className="site-footer">
        <div className="wide">
          <Link to="/" className="brand">
            <img src="/compass.svg" alt="" width="33" height="33" />
            <span>
              Scheme<strong>Sathi</strong>
            </span>
          </Link>
          <p>{t('unofficial')}</p>
          <Link to="/privacy">{t('privacy')}</Link>
        </div>
      </footer>
      <CompareTray />
      <ChatWidget />
      {notice && (
        <div className="toast" role="status">
          {notice}
        </div>
      )}
    </>
  )
}

function SchemeRoute() {
  const { pathname } = useLocation()
  return <Detail key={pathname} />
}
