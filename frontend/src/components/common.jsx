import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowUpRight,
  Bookmark,
  BriefcaseBusiness,
  Check,
  CircleDollarSign,
  ClipboardList,
  GraduationCap,
  Heart,
  HeartHandshake,
  House,
  Mic,
  Scale,
  ShieldAlert,
  Sprout,
  Stethoscope,
  Users,
  X,
} from 'lucide-react'
import { useApp } from '../services/context'

export const categoryIcons = {
  scholarship: GraduationCap,
  farmer: Sprout,
  women: HeartHandshake,
  health: Stethoscope,
  education: GraduationCap,
  housing: House,
  employment: BriefcaseBusiness,
  pension: CircleDollarSign,
  business: BriefcaseBusiness,
  disability: Heart,
  senior: Users,
}

export function VoiceButton({ onText }) {
  const { lang, local, setNotice } = useApp()
  const [listening, setListening] = useState(false)
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition
  function listen() {
    const recognition = new Recognition()
    recognition.lang = lang === 'hi' ? 'hi-IN' : 'en-IN'
    recognition.onresult = (event) => onText(event.results[0][0].transcript)
    recognition.onend = () => setListening(false)
    recognition.onerror = () =>
      setNotice(
        local(
          'Voice input is unavailable. You can type your search.',
          'वॉइस इनपुट उपलब्ध नहीं है। आप टाइप कर सकते हैं।',
        ),
      )
    try {
      recognition.start()
      setListening(true)
    } catch {
      recognition.onerror()
    }
  }
  const label = local('Speak your search', 'अपनी खोज बोलें')
  return (
    <button
      type="button"
      className="icon-button"
      aria-label={label}
      title={
        Recognition
          ? label
          : local('Voice input is unavailable in this browser', 'इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है')
      }
      aria-pressed={listening}
      disabled={!Recognition || listening}
      onClick={listen}
    >
      <Mic size={19} />
    </button>
  )
}

export function FraudAlert() {
  const { t } = useApp()
  return (
    <aside className="fraud">
      <ShieldAlert aria-hidden="true" />
      <div>
        <strong>{t('beforeYouApply')}</strong>
        <p>{t('warning')}</p>
      </div>
    </aside>
  )
}

export function LoadState({ children }) {
  const { loading, loadError, refreshCatalog, t } = useApp()
  if (loading)
    return (
      <div className="skeleton" role="status">
        {t('loading')}
      </div>
    )
  if (loadError)
    return (
      <div className="empty" role="alert">
        <p>{loadError}</p>
        <button onClick={refreshCatalog}>{t('tryAgain')}</button>
      </div>
    )
  return children
}

export function SchemeCard({ scheme }) {
  const { t, tx, local, meta, match, activity, patchActivity, compare, toggleCompare, setNotice } =
    useApp()
  const category = scheme.categories[0]
  const Icon = categoryIcons[category] || ClipboardList
  const saved = activity[scheme.id]?.saved ?? false
  const checked = compare.includes(scheme.id)
  const result = match[scheme.id]
  function save() {
    patchActivity(scheme.id, { saved: !saved }).catch((error) => setNotice(error.message))
  }
  return (
    <article className="scheme-card">
      <header>
        <span className={`category-icon ${category}`}>
          <Icon size={21} aria-hidden="true" />
        </span>
        <span className="badge">{t(scheme.window)}</span>
      </header>
      <p className="eyebrow">
        {tx(meta.categories[category])} <span aria-hidden="true">·</span>{' '}
        {scheme.state || local('Central', 'केंद्र')}
      </p>
      <h3>
        <Link to={`/schemes/${scheme.id}`}>{tx(scheme.name)}</Link>
      </h3>
      <p className="muted">{tx(scheme.department)}</p>
      <p>{tx(scheme.benefits)}</p>
      {result && (
        <div className={`match ${result.status}`}>
          <span>{t(result.status)}</span>
          <meter
            min="0"
            max="100"
            value={result.score}
            aria-label={local('Criteria match score', 'मानदंड मिलान स्कोर')}
          >
            {result.score}%
          </meter>
        </div>
      )}
      <footer>
        <Link to={`/schemes/${scheme.id}`}>
          {t('details')} <ArrowUpRight size={15} />
        </Link>
        <div className="row">
          <button
            className="icon-button"
            title={t('save')}
            aria-label={saved ? t('unsave') : t('save')}
            aria-pressed={saved}
            onClick={save}
          >
            <Bookmark size={18} fill={saved ? 'currentColor' : 'none'} />
          </button>
          <button
            className="icon-button"
            title={t('compare')}
            aria-label={t('compare')}
            aria-pressed={checked}
            onClick={() => toggleCompare(scheme.id)}
          >
            <Scale size={18} />
          </button>
        </div>
      </footer>
    </article>
  )
}

export function CompareTray() {
  const { compare, catalog, toggleCompare, tx, local, t } = useApp()
  if (!compare.length) return null
  return (
    <aside className="compare-tray" aria-label={t('compare')}>
      <strong>
        {t('compare')} ({compare.length}/3)
      </strong>
      <div className="row wrap">
        {compare.map((id) => (
          <button key={id} onClick={() => toggleCompare(id)}>
            {tx(catalog.find((row) => row.id === id)?.name) || id} <X size={14} />
          </button>
        ))}
      </div>
      {compare.length > 1 && (
        <Link className="button primary" to="/compare">
          {local('View comparison', 'तुलना देखें')}
        </Link>
      )}
    </aside>
  )
}

export function Checkmark({ status }) {
  if (status === 'met') return <Check size={18} aria-hidden="true" />
  return <span className="status-dot" aria-hidden="true" />
}
