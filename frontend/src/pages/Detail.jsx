import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, ArrowUpRight, Bookmark, ClipboardList, MessageCircle, Share2 } from 'lucide-react'
import { Checkmark, FraudAlert, LoadState, SchemeCard } from '../components/common'
import { api } from '../services/api'
import { useApp } from '../services/context'
import { fieldMap, sensitiveInput } from '../services/fields'
import { FieldInput } from './Discover'

function Eligibility({ node }) {
  const { local, tx } = useApp()
  if (!node) return null
  if (node.rules)
    return (
      <div className="criteria-group">
        <p className="eyebrow">
          {node.operator === 'and'
            ? local('All of these', 'ये सभी')
            : local('Any of these', 'इनमें से कोई एक')}
        </p>
        {node.rules.map((row, i) => (
          <Eligibility key={row.check_key ?? i} node={row} />
        ))}
      </div>
    )
  return (
    <div className={`criterion ${node.status ?? 'unknown'}`}>
      <Checkmark status={node.status} />
      <span>{tx(node.label)}</span>
      <small>
        {node.status === 'met'
          ? local('Met', 'पूरी')
          : node.status === 'unmet'
            ? local('Unmet', 'अधूरी')
            : local('Unknown', 'अज्ञात')}
      </small>
    </div>
  )
}

function ruleFields(rule) {
  return rule.rules ? rule.rules.flatMap(ruleFields) : [rule]
}

export default function Detail() {
  const { id } = useParams()
  const {
    catalog,
    t,
    tx,
    local,
    match,
    activity,
    session,
    profile,
    patchActivity,
    setNotice,
    setChatScheme,
  } = useApp()
  const [trial, setTrial] = useState(null)
  const [scenario, setScenario] = useState(null)
  const [report, setReport] = useState('')
  const [error, setError] = useState('')
  const [reported, setReported] = useState(null)
  const [feedbackSent, setFeedbackSent] = useState({})
  useEffect(() => {
    let current = true
    api(`/schemes/${id}`)
      .then((value) => {
        if (current && Number.isInteger(value.reported_applications))
          setReported(value.reported_applications)
      })
      .catch(() => {})
    return () => {
      current = false
    }
  }, [id])
  const scheme = catalog.find((row) => row.id === id)
  if (!scheme)
    return (
      <LoadState>
        <main className="page wide empty">{t('noResults')}</main>
      </LoadState>
    )

  const result = scenario ?? match[id]
  const record = activity[id] ?? { documents: [] }
  const similar = catalog
    .filter((row) => row.id !== id && row.categories.some((key) => scheme.categories.includes(key)))
    .slice(0, 3)
  const criteria = ruleFields(scheme.rules)
  const confirmations = criteria.filter((rule) => rule.check_key)
  const relevant = [
    ...new Set(criteria.map((rule) => rule.field).concat(['income_annual', 'category', 'percentage'])),
  ]
    .map((key) => fieldMap[key])
    .filter(Boolean)

  function patch(data) {
    patchActivity(id, data).catch((problem) => setNotice(problem.message))
  }

  async function simulate(event) {
    event.preventDefault()
    setError('')
    try {
      const results = await api('/recommendations', {
        method: 'POST',
        body: { scheme_id: id, profile: trial ?? profile },
      })
      setScenario(results[0])
    } catch (problem) {
      setError(problem.message)
    }
  }

  async function feedback(kind) {
    setError('')
    if (kind === 'report' && sensitiveInput(report)) {
      setError(
        local(
          'Remove identification, account, and verification numbers.',
          'पहचान, खाता और सत्यापन नंबर हटाएँ।',
        ),
      )
      return
    }
    try {
      await api(`/schemes/${id}/feedback`, {
        method: 'POST',
        auth: true,
        body: { kind, message: kind === 'report' ? report : '' },
      })
      setReport('')
      setFeedbackSent((previous) => ({ ...previous, [kind]: true }))
      if (kind === 'applied')
        api(`/schemes/${id}`)
          .then((row) => setReported(row.reported_applications))
          .catch(() => {})
      setNotice(local('Feedback received.', 'प्रतिक्रिया मिल गई।'))
    } catch (problem) {
      setError(problem.message)
    }
  }

  return (
    <main className="wide page">
      <Link className="back-link" to="/find">
        <ArrowLeft size={16} />
        {t('find')}
      </Link>
      <header className="detail-heading">
        <span className="badge">
          {local(
            scheme.level === 'central' ? 'Central scheme' : 'State scheme',
            scheme.level === 'central' ? 'केंद्रीय योजना' : 'राज्य योजना',
          )}
        </span>
        <h1>{tx(scheme.name)}</h1>
        <p className="muted">{tx(scheme.department)}</p>
        <p>{tx(scheme.summary)}</p>
      </header>
      <FraudAlert />
      <div className="detail-layout">
        <div className="stack">
          <section className="panel">
            <h2>{local('Benefits', 'लाभ')}</h2>
            <p>{tx(scheme.benefits)}</p>
          </section>
          <section className="panel">
            <h2>{t('requirements')}</h2>
            {result && (
              <p className={`match ${result.status}`}>
                {t(result.status)} · {result.score}%
              </p>
            )}
            <Eligibility node={result?.breakdown ?? scheme.rules} />
            <details className="simulator">
              <summary>{local('What if I change an answer?', 'उत्तर बदलने पर क्या होगा?')}</summary>
              <form onSubmit={simulate}>
                <div className="form-grid">
                  {relevant.map((field) => (
                    <label key={field[0]}>
                      {local(field[1], field[2])}
                      <FieldInput
                        field={field}
                        value={(trial ?? profile)[field[0]]}
                        onChange={(value) => setTrial({ ...(trial ?? profile), [field[0]]: value })}
                      />
                    </label>
                  ))}
                  {confirmations.map((rule) => (
                    <label key={rule.check_key}>
                      {tx(rule.label)}
                      <select
                        value={String((trial ?? profile).source_checks?.[rule.check_key] ?? '')}
                        onChange={(event) => {
                          const current = trial ?? profile
                          const checks = { ...current.source_checks }
                          if (event.target.value === '') delete checks[rule.check_key]
                          else checks[rule.check_key] = event.target.value === 'true'
                          setTrial({ ...current, source_checks: checks })
                        }}
                      >
                        <option value="">{local('Unknown', 'अज्ञात')}</option>
                        <option value="true">{local('Yes', 'हाँ')}</option>
                        <option value="false">{local('No', 'नहीं')}</option>
                      </select>
                    </label>
                  ))}
                </div>
                <button className="primary">{local('Check this scenario', 'इस स्थिति की जाँच करें')}</button>
              </form>
            </details>
          </section>
          <section className="panel">
            <h2>{t('documents')}</h2>
            <p className="muted">
              {local(
                'Check off the documents you already have. Keep them with you for the official application.',
                'जो दस्तावेज़ आपके पास हैं उन्हें चिह्नित करें। आधिकारिक आवेदन के लिए उन्हें अपने पास रखें।',
              )}
            </p>
            {scheme.documents.map((document) => (
              <label className="doc" key={document.id}>
                <input
                  type="checkbox"
                  checked={record.documents.includes(document.id)}
                  onChange={(event) =>
                    patch({
                      documents: event.target.checked
                        ? [...record.documents, document.id]
                        : record.documents.filter((key) => key !== document.id),
                    })
                  }
                />
                <span>
                  <strong>{tx(document.label)}</strong>
                  <small>{tx(document.guidance)}</small>
                </span>
              </label>
            ))}
          </section>
          <section className="panel">
            <h2>{t('application')}</h2>
            <ol className="roadmap">
              {scheme.steps.map((step, index) => (
                <li key={index}>{tx(step)}</li>
              ))}
            </ol>
            <h3>{local('Before submitting', 'आवेदन जमा करने से पहले')}</h3>
            <p>{tx(scheme.source_note)}</p>
            <p>
              {local(
                'Check that your documents and application cycle match the official scheme record before submitting.',
                'आवेदन देने से पहले जाँचें कि दस्तावेज़ और आवेदन सत्र सरकारी योजना से मिलते हों।',
              )}
            </p>
            <details>
              <summary>{local('Where do I submit the application?', 'आवेदन कहाँ जमा करूँ?')}</summary>
              <p>
                <a href={scheme.official_url} target="_blank" rel="noreferrer">
                  {t('official')}
                </a>
              </p>
            </details>
            <details>
              <summary>
                {local('Who confirms my eligibility?', 'मेरी पात्रता की पुष्टि कौन करता है?')}
              </summary>
              <p>
                {local(
                  'The administering department confirms your eligibility after reviewing the official application.',
                  'संबंधित विभाग आधिकारिक आवेदन की समीक्षा करके आपकी पात्रता की पुष्टि करता है।',
                )}
              </p>
            </details>
          </section>
          <section className="panel">
            <h2>{local('Help keep this information current', 'इस जानकारी को अद्यतन रखने में मदद करें')}</h2>
            {reported > 0 && (
              <p>
                {local(`${reported} people reported applying`, `${reported} लोगों ने आवेदन की सूचना दी`)}
              </p>
            )}
            {session ? (
              <>
                <div className="row wrap">
                  <button disabled={feedbackSent.correct} onClick={() => feedback('correct')}>
                    {local('Information was correct', 'जानकारी सही थी')}
                  </button>
                  <button disabled={feedbackSent.applied} onClick={() => feedback('applied')}>
                    {local('I applied successfully', 'मैंने आवेदन कर दिया')}
                  </button>
                </div>
                <form
                  onSubmit={(event) => {
                    event.preventDefault()
                    feedback('report')
                  }}
                >
                  <label>
                    {local('Report an outdated detail', 'पुरानी जानकारी की रिपोर्ट करें')}
                    <textarea
                      value={report}
                      onChange={(event) => setReport(event.target.value)}
                      maxLength={500}
                      required
                    />
                  </label>
                  <button>{t('send')}</button>
                </form>
              </>
            ) : (
              <Link to="/account">
                {local('Sign in to leave feedback', 'प्रतिक्रिया के लिए साइन इन करें')}
              </Link>
            )}
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
          </section>
        </div>
        <aside className="panel apply-panel">
          <h2>{t('application')}</h2>
          <p className="badge">{t(scheme.window)}</p>
          {scheme.start_date && (
            <p>
              {local('Opening date', 'शुरुआत की तारीख')} <time>{scheme.start_date}</time>
            </p>
          )}
          {scheme.deadline && scheme.deadline !== 'always-open' && (
            <p>
              {local('Listed application deadline', 'सूचीबद्ध अंतिम तिथि')} <time>{scheme.deadline}</time>
            </p>
          )}
          <p>
            {t('verified')} <time>{scheme.last_verified}</time>
          </p>
          <a className="button primary" href={scheme.official_url} target="_blank" rel="noreferrer">
            {t('official')} <ArrowUpRight size={18} />
          </a>
          <a href={scheme.source_url} target="_blank" rel="noreferrer">
            {t('source')} <ArrowUpRight size={15} />
          </a>
          <button aria-pressed={Boolean(record.saved)} onClick={() => patch({ saved: !record.saved })}>
            <Bookmark size={18} />
            {t(record.saved ? 'unsave' : 'save')}
          </button>
          <button onClick={() => patch({ saved: true, status: record.status ?? 'interested' })}>
            <ClipboardList size={18} />
            {local('Add to tracker', 'ट्रैकर में जोड़ें')}
          </button>
          <button onClick={() => setChatScheme(id)}>
            <MessageCircle size={18} />
            {t('chat')}
          </button>
          <button
            onClick={() =>
              navigator.clipboard.writeText(window.location.href).then(
                () => setNotice(local('Link copied.', 'लिंक कॉपी हुआ।')),
                (problem) => setNotice(problem.message),
              )
            }
          >
            <Share2 size={18} />
            {local('Copy link', 'लिंक कॉपी करें')}
          </button>
          <a
            href={`https://wa.me/?text=${encodeURIComponent(window.location.href)}`}
            target="_blank"
            rel="noreferrer"
          >
            {local('Share on WhatsApp', 'व्हाट्सऐप पर साझा करें')}
          </a>
        </aside>
      </div>
      {similar.length > 0 && (
        <section className="section">
          <h2>{local('Similar schemes', 'मिलती-जुलती योजनाएँ')}</h2>
          <div className="scheme-grid">
            {similar.map((row) => (
              <SchemeCard key={row.id} scheme={row} />
            ))}
          </div>
        </section>
      )}
    </main>
  )
}

export function Compare() {
  const { catalog, compare, tx, t, local } = useApp()
  const rows = compare.map((id) => catalog.find((scheme) => scheme.id === id)).filter(Boolean)
  if (rows.length < 2)
    return (
      <main className="wide page empty">
        <Link to="/find">
          {local('Choose at least two schemes to compare.', 'तुलना के लिए कम से कम दो योजनाएँ चुनें।')}
        </Link>
      </main>
    )
  const columns = [
    [local('Benefit', 'लाभ'), (row) => tx(row.benefits)],
    [t('requirements'), (row) => <Eligibility node={row.rules} />],
    [t('documents'), (row) => row.documents.map((doc) => tx(doc.label)).join(', ')],
    [
      local('Deadline', 'अंतिम तिथि'),
      (row) => (row.deadline && row.deadline !== 'always-open' ? row.deadline : t(row.window)),
    ],
    [
      t('application'),
      (row) => (
        <ol>
          {row.steps.map((step, index) => (
            <li key={index}>{tx(step)}</li>
          ))}
        </ol>
      ),
    ],
    [
      t('official'),
      (row) => (
        <a href={row.official_url} target="_blank" rel="noreferrer">
          {t('official')}
        </a>
      ),
    ],
  ]
  return (
    <main className="wide page">
      <h1>{t('compare')}</h1>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th scope="col">{local('Scheme', 'योजना')}</th>
              {rows.map((row) => (
                <th key={row.id} scope="col">
                  <Link to={`/schemes/${row.id}`}>{tx(row.name)}</Link>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {columns.map(([title, show]) => (
              <tr key={title}>
                <th scope="row">{title}</th>
                {rows.map((row) => (
                  <td key={row.id}>{show(row)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  )
}
