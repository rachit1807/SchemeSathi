import { createContext, useContext, useEffect, useState } from 'react'
import en from '../i18n/en.json'
import hi from '../i18n/hi.json'
import { api, getSession, watchSession } from './api'

const Context = createContext(null)
const publicCacheKey = 'ss-public-catalog-v1'
export const useApp = () => useContext(Context)

export function AppProvider({ children }) {
  const [lang, setLang] = useState(() => (localStorage.getItem('ss-language') === 'hi' ? 'hi' : 'en'))
  const [mode, setMode] = useState(() => localStorage.getItem('ss-appearance') || 'light')
  const [session, setSession] = useState(getSession)
  const [catalog, setCatalog] = useState([])
  const [meta, setMeta] = useState({ states: {}, categories: {} })
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState('')
  const [usingCachedCatalog, setUsingCachedCatalog] = useState(false)
  const [notice, setNotice] = useState('')
  const [profile, setProfile] = useState({})
  const [match, setMatch] = useState({})
  const [activity, setActivity] = useState({})
  const [compare, setCompare] = useState([])
  const [chatScheme, setChatScheme] = useState(null)
  const t = (key) => (lang === 'hi' ? hi : en)[key] ?? key
  const tx = (text) => text?.[lang] ?? text?.en ?? ''
  const local = (english, hindi) => (lang === 'hi' ? hindi : english)

  async function refreshCatalog() {
    setLoading(true)
    setLoadError('')
    try {
      const [schemes, metadata] = await Promise.all([api('/schemes'), api('/metadata')])
      setCatalog(schemes)
      setMeta(metadata)
      setUsingCachedCatalog(false)
      try {
        localStorage.setItem(publicCacheKey, JSON.stringify({ schemes, metadata }))
      } catch {
        // Online browsing still works when browser storage is unavailable.
      }
    } catch (error) {
      try {
        const cached = JSON.parse(localStorage.getItem(publicCacheKey))
        if (!Array.isArray(cached?.schemes) || !cached?.metadata) throw error
        setCatalog(cached.schemes)
        setMeta(cached.metadata)
        setUsingCachedCatalog(true)
      } catch {
        setLoadError(error.message)
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => watchSession(setSession), [])
  useEffect(() => {
    refreshCatalog()
  }, [])
  useEffect(() => {
    localStorage.setItem('ss-language', lang)
    document.documentElement.lang = lang
  }, [lang])
  useEffect(() => {
    localStorage.setItem('ss-appearance', mode)
    document.documentElement.dataset.mode = mode
  }, [mode])
  useEffect(() => {
    if (!notice) return undefined
    const timeout = setTimeout(() => setNotice(''), 4200)
    return () => clearTimeout(timeout)
  }, [notice])

  const email = session?.user.email
  useEffect(
    () =>
      watchSession((next) => {
        if (!next) {
          setProfile({})
          setMatch({})
          setActivity({})
        }
      }),
    [],
  )
  useEffect(() => {
    let live = true
    setActivity({})
    if (email) {
      api('/activity', { auth: true })
        .then((rows) => {
          if (live) setActivity(Object.fromEntries(rows.map((row) => [row.scheme_id, row])))
        })
        .catch((error) => {
          if (live) setNotice(error.message)
        })
    }
    return () => {
      live = false
    }
  }, [email])

  async function recommend(answers) {
    const rows = await api('/recommendations', {
      method: 'POST',
      body: { profile: answers, record_metrics: true },
    })
    setProfile(answers)
    setMatch(Object.fromEntries(rows.map((row) => [row.scheme_id, row])))
  }

  async function patchActivity(id, patch) {
    if (session) {
      const row = await api(`/activity/${id}`, { method: 'PATCH', auth: true, body: patch })
      setActivity((previous) => ({ ...previous, [id]: row }))
      return
    }
    setActivity((previous) => {
      const row = previous[id] ?? { scheme_id: id, documents: [], history: [] }
      const history =
        'status' in patch && row.status !== patch.status
          ? [...row.history, { status: patch.status, at: new Date().toISOString() }]
          : row.history
      return { ...previous, [id]: { ...row, ...patch, history } }
    })
  }

  function toggleCompare(id) {
    if (compare.length === 3 && !compare.includes(id)) {
      setNotice(local('Compare up to three schemes at once.', 'एक बार में तीन योजनाओं की तुलना करें।'))
      return
    }
    setCompare((previous) =>
      previous.includes(id) ? previous.filter((key) => key !== id) : [...previous, id],
    )
  }

  return (
    <Context.Provider
      value={{
        lang,
        setLang,
        mode,
        setMode,
        t,
        tx,
        local,
        session,
        catalog,
        meta,
        loading,
        loadError,
        usingCachedCatalog,
        refreshCatalog,
        notice,
        setNotice,
        profile,
        match,
        recommend,
        activity,
        patchActivity,
        compare,
        toggleCompare,
        chatScheme,
        setChatScheme,
      }}
    >
      {children}
    </Context.Provider>
  )
}
