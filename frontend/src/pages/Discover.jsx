import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { Compass, SlidersHorizontal } from 'lucide-react'
import { LoadState, SchemeCard } from '../components/common'
import { api } from '../services/api'
import { useApp } from '../services/context'
import { fieldMap, fields, sensitiveInput } from '../services/fields'
import { SearchBox } from './Home'

export function FieldInput({ field, value, onChange }) {
  const { local, meta } = useApp()
  const [, en, hi, config] = field
  const options =
    config === 'states' ? Object.entries(meta.states).map(([eng, hin]) => [eng, eng, hin]) : config
  if (Array.isArray(options))
    return (
      <select
        aria-label={local(en, hi)}
        value={value ?? ''}
        onChange={(event) => {
          onChange(options.find((option) => String(option[0]) === event.target.value)?.[0])
        }}
      >
        <option value="">{local('Choose an answer', 'उत्तर चुनें')}</option>
        {options.map(([key, eng, hin]) => (
          <option key={String(key)} value={String(key)}>
            {local(eng, hin)}
          </option>
        ))}
      </select>
    )
  return (
    <input
      aria-label={local(en, hi)}
      {...config}
      value={value ?? ''}
      onChange={(event) => {
        const entry = event.target.value
        onChange(entry === '' ? undefined : config.type === 'number' ? Number(entry) : entry)
      }}
    />
  )
}

export default function Discover() {
  const { catalog, match, meta, lang, local, t, tx, profile, recommend } = useApp()
  const [params, setParams] = useSearchParams()
  const location = useLocation()
  const navigate = useNavigate()
  const query = location.state?.query ?? params.get('q') ?? ''
  const [result, setResult] = useState(null)
  const [extracted, setExtracted] = useState(null)
  const [error, setError] = useState('')
  const [sorting, setSorting] = useState('match')
  const [matchStatus, setMatchStatus] = useState('')
  const [matching, setMatching] = useState(false)
  const [page, setPage] = useState(1)
  const dialog = useRef(null)
  useEffect(() => {
    setPage(1)
  }, [params, query, sorting, matchStatus])

  useEffect(() => {
    let live = true
    setError('')
    setResult(null)
    setExtracted(null)
    if (query) {
      if (sensitiveInput(query)) {
        setError('Remove identification, bank account and verification numbers.')
        setResult([])
        return undefined
      }
      const body = { text: query }
      Promise.all([api('/search', { method: 'POST', body }), api('/extract', { method: 'POST', body })])
        .then(([schemes, answers]) => {
          if (live) {
            setResult(schemes)
            if (Object.keys(answers).length) setExtracted(answers)
          }
        })
        .catch((problem) => {
          if (live) {
            setError(problem.message)
            setResult([])
          }
        })
    }
    return () => {
      live = false
    }
  }, [query])

  function filter(key, value) {
    const next = new URLSearchParams(params)
    if (value) next.set(key, value)
    else next.delete(key)
    setParams(next, { state: location.state })
  }

  function changeQuery(value) {
    const next = new URLSearchParams(params)
    next.delete('q')
    navigate({ pathname: '/find', search: next.toString() }, { state: value ? { query: value } : null })
  }

  async function confirm() {
    setMatching(true)
    setError('')
    try {
      await recommend({ ...profile, ...extracted })
      changeQuery('')
    } catch (problem) {
      setError(problem.message)
    } finally {
      setMatching(false)
    }
  }

  const selected = (query ? (result ?? []) : catalog).filter(
    (row) =>
      (!params.get('category') || row.categories.includes(params.get('category'))) &&
      (!params.get('state') || !row.state || row.state === params.get('state')) &&
      (!params.get('level') || row.level === params.get('level')) &&
      (!params.get('benefit') || row.benefit_type === params.get('benefit')) &&
      (!params.get('window') || row.window === params.get('window')) &&
      (!matchStatus || match[row.id]?.status === matchStatus),
  )
  const rank = { eligible: 4, 'likely-eligible': 3, 'need-more-info': 2, 'not-eligible': 1 }
  selected.sort((a, b) => {
    if (sorting === 'benefit') return (b.benefit_amount ?? -1) - (a.benefit_amount ?? -1)
    if (sorting === 'deadline') return (a.deadline ?? '9999').localeCompare(b.deadline ?? '9999')
    return (
      (rank[match[b.id]?.status] ?? 0) - (rank[match[a.id]?.status] ?? 0) ||
      (match[b.id]?.score ?? 0) - (match[a.id]?.score ?? 0)
    )
  })
  const allowed = selected.filter((row) =>
    ['eligible', 'likely-eligible'].includes(match[row.id]?.status),
  ).length
  const filters = [
    [
      'category',
      local('Category', 'श्रेणी'),
      Object.entries(meta.categories).map(([key, value]) => [key, tx(value)]),
    ],
    [
      'state',
      local('State or union territory', 'राज्य या केंद्र शासित प्रदेश'),
      Object.entries(meta.states).map(([key, hi]) => [key, lang === 'hi' ? hi : key]),
    ],
    [
      'level',
      local('Government level', 'सरकारी स्तर'),
      [
        ['central', local('Central', 'केंद्र')],
        ['state', local('State', 'राज्य')],
      ],
    ],
    [
      'benefit',
      local('Benefit type', 'लाभ का प्रकार'),
      [
        ['cash', local('Cash', 'नकद')],
        ['subsidy', local('Subsidy', 'सब्सिडी')],
        ['loan', local('Loan', 'ऋण')],
        ['insurance', local('Insurance', 'बीमा')],
        ['service', local('Service', 'सेवा')],
        ['pension', local('Pension', 'पेंशन')],
      ],
    ],
    [
      'window',
      local('Application window', 'आवेदन अवधि'),
      ['open', 'closing-soon', 'always-open', 'upcoming', 'closed', 'verify-at-source'].map((key) => [
        key,
        t(key),
      ]),
    ],
  ]
  const filterControls = (
    <>
      <h2>
        <SlidersHorizontal size={19} />
        {local('Filters', 'फ़िल्टर')}
      </h2>
      {filters.map(([key, label, options]) => (
        <label key={key}>
          {label}
          <select value={params.get(key) || ''} onChange={(event) => filter(key, event.target.value)}>
            <option value="">{local('All', 'सभी')}</option>
            {options.map(([value, title]) => (
              <option key={value} value={value}>
                {title}
              </option>
            ))}
          </select>
        </label>
      ))}
      <label>
        {local('Eligibility', 'पात्रता')}
        <select value={matchStatus} onChange={(event) => setMatchStatus(event.target.value)}>
          <option value="">{local('All', 'सभी')}</option>
          {Object.keys(rank).map((key) => (
            <option key={key} value={key}>
              {t(key)}
            </option>
          ))}
        </select>
      </label>
      <button
        onClick={() => {
          navigate('/find', { state: null })
          setMatchStatus('')
        }}
      >
        {t('reset')}
      </button>
    </>
  )
  return (
    <main className="wide page">
      <div className="section-heading">
        <h1>{t('find')}</h1>
        <Link className="button outline" to="/wizard">
          <Compass size={18} />
          {t('wizard')}
        </Link>
      </div>
      <SearchBox key={query} initial={query} onSearch={changeQuery} />
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {extracted && (
        <section className="panel extracted">
          <h2>{local('Confirm details from your search', 'खोज से मिली जानकारी की पुष्टि करें')}</h2>
          <div className="form-grid">
            {Object.entries(extracted).map(
              ([key, value]) =>
                fieldMap[key] && (
                  <label key={key}>
                    {local(fieldMap[key][1], fieldMap[key][2])}
                    <FieldInput
                      field={fieldMap[key]}
                      value={value}
                      onChange={(next) => setExtracted((previous) => ({ ...previous, [key]: next }))}
                    />
                  </label>
                ),
            )}
          </div>
          <button className="primary" disabled={matching} onClick={confirm}>
            {t('finish')}
          </button>
        </section>
      )}
      <div className="results-layout">
        <aside className="filters panel desktop-filters">{filterControls}</aside>
        <dialog ref={dialog} className="filter-sheet panel" aria-label={local('Filters', 'फ़िल्टर')}>
          <div className="filters">{filterControls}</div>
          <button className="primary mt-4" onClick={() => dialog.current?.close()}>
            {local('Show results', 'नतीजे देखें')}
          </button>
        </dialog>
        <div>
          <div className="section-heading">
            <button className="mobile-filters" onClick={() => dialog.current?.showModal()}>
              <SlidersHorizontal size={18} />
              {local('Filters', 'फ़िल्टर')}
            </button>
            <p>
              {Object.keys(match).length
                ? local(
                    `You may qualify for ${allowed} of ${selected.length} schemes shown`,
                    `दिखाई गई ${selected.length} में से ${allowed} योजनाओं के लिए आप पात्र हो सकते हैं`,
                  )
                : local(`${selected.length} schemes`, `${selected.length} योजनाएँ`)}
            </p>
            <select
              aria-label={local('Sort schemes', 'योजनाएँ क्रमबद्ध करें')}
              value={sorting}
              onChange={(event) => setSorting(event.target.value)}
            >
              <option value="match">{local('Best match', 'सर्वश्रेष्ठ मिलान')}</option>
              <option value="deadline">{local('Deadline', 'अंतिम तिथि')}</option>
              <option value="benefit">{local('Listed benefit amount', 'सूचीबद्ध लाभ राशि')}</option>
            </select>
          </div>
          <LoadState>
            {query && result === null ? (
              <div className="skeleton" role="status">
                {t('loading')}
              </div>
            ) : selected.length ? (
              <>
                <div className="scheme-grid results-grid">
                  {selected.slice(0, page * 18).map((row) => (
                    <SchemeCard key={row.id} scheme={row} />
                  ))}
                </div>
                {selected.length > page * 18 && (
                  <button className="mt-4" onClick={() => setPage((current) => current + 1)}>
                    {local('Show more schemes', 'और योजनाएँ देखें')}
                  </button>
                )}
              </>
            ) : (
              <div className="empty">{t('noResults')}</div>
            )}
          </LoadState>
        </div>
      </div>
    </main>
  )
}

export function Wizard() {
  const { local, t, profile, recommend } = useApp()
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [answers, setAnswers] = useState(profile)
  const [error, setError] = useState('')
  const [count, setCount] = useState(null)
  const [busy, setBusy] = useState(false)
  const questions = fields.slice(0, 20)
  const current = questions[step]
  const [key, en, hi] = current
  const strength = questions.filter(([field]) => answers[field] !== undefined).length

  useEffect(() => {
    if (
      !strength ||
      Object.values(answers).some((value) => typeof value === 'string' && sensitiveInput(value))
    )
      return undefined
    let live = true
    const timeout = setTimeout(
      () =>
        api('/recommendations', { method: 'POST', body: { profile: answers } })
          .then((rows) => {
            if (live)
              setCount(rows.filter((row) => ['eligible', 'likely-eligible'].includes(row.status)).length)
          })
          .catch(() => {
            if (live) setCount(null)
          }),
      350,
    )
    return () => {
      live = false
      clearTimeout(timeout)
    }
  }, [answers, strength])

  function answer(value) {
    setError('')
    setAnswers((previous) => ({ ...previous, [key]: value }))
  }

  async function finish(values = answers) {
    setError('')
    if (Object.values(values).some((value) => typeof value === 'string' && sensitiveInput(value))) {
      setError(
        local(
          'Remove identification, account, or verification numbers.',
          'पहचान, खाता या सत्यापन नंबर हटाएँ।',
        ),
      )
      return
    }
    setBusy(true)
    try {
      await recommend(values)
      navigate('/find')
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  function advance(event) {
    event.preventDefault()
    if (typeof answers[key] === 'string' && sensitiveInput(answers[key])) {
      setError(
        local(
          'Remove identification, account, or verification numbers.',
          'पहचान, खाता या सत्यापन नंबर हटाएँ।',
        ),
      )
    } else if (step === questions.length - 1) {
      finish()
    } else {
      setStep((previous) => previous + 1)
    }
  }

  function skip() {
    const values = { ...answers, [key]: undefined }
    setAnswers(values)
    setError('')
    if (step === questions.length - 1) finish(values)
    else setStep((previous) => previous + 1)
  }

  return (
    <main className="wide page">
      <section className="wizard panel">
        <span className="category-icon farmer">
          <Compass size={26} />
        </span>
        <p className="eyebrow">
          {local(
            `Question ${step + 1} of ${questions.length}`,
            `प्रश्न ${step + 1} / ${questions.length}`,
          )}
        </p>
        <progress
          value={step + 1}
          max={questions.length}
          aria-label={local('Questionnaire progress', 'प्रश्नावली प्रगति')}
        />
        <h1>{local(en, hi)}</h1>
        <p>
          {local(
            'Every answer is optional. You can use the questionnaire for yourself or someone else.',
            'हर उत्तर वैकल्पिक है। अपने लिए या किसी और के लिए जवाब दें।',
          )}
        </p>
        <form onSubmit={advance}>
          <FieldInput field={current} value={answers[key]} onChange={answer} />
          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}
          <div className="row wrap wizard-buttons">
            <button
              type="button"
              disabled={!step || busy}
              onClick={() => {
                setError('')
                setStep(step - 1)
              }}
            >
              {t('back')}
            </button>
            <button type="button" disabled={busy} onClick={skip}>
              {t('skip')}
            </button>
            <button className="primary" disabled={busy}>
              {step === questions.length - 1 ? t('finish') : t('next')}
            </button>
          </div>
          {step < questions.length - 1 && (
            <button className="text-button" type="button" disabled={busy} onClick={() => finish()}>
              {t('finish')}
            </button>
          )}
        </form>
        <div className="wizard-progress">
          <p>
            {local('Profile strength', 'प्रोफ़ाइल की पूर्णता')}{' '}
            <strong>{Math.round((strength / questions.length) * 100)}%</strong>
          </p>
          <meter
            value={strength}
            max={questions.length}
            aria-label={local('Profile strength', 'प्रोफ़ाइल की पूर्णता')}
          />
          {count !== null && strength > 0 && (
            <p role="status">
              {local(`${count} potential matches so far`, `अब तक ${count} संभावित मिलान`)}
            </p>
          )}
        </div>
      </section>
    </main>
  )
}
