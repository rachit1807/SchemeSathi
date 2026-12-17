import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BarChart, Bar, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api, download } from '../services/api'
import { useApp } from '../services/context'
import { fields } from '../services/fields'

function parseRules(group, index, replacement) {
  const rules = group.rules.slice()
  if (replacement) rules[index] = replacement
  else rules.splice(index, 1)
  return { ...group, rules }
}

function RuleBuilder({ group, onChange }) {
  return (
    <div className="rule-builder">
      <label>
        Group logic
        <select
          value={group.operator}
          onChange={(event) => onChange({ ...group, operator: event.target.value })}
        >
          <option value="and">All criteria</option>
          <option value="or">Any criterion</option>
        </select>
      </label>
      {group.rules.map((rule, index) => (
        <div className="rule-row" key={index}>
          {rule.rules ? (
            <RuleBuilder
              group={rule}
              onChange={(replacement) => onChange(parseRules(group, index, replacement))}
            />
          ) : (
            <RuleEditor
              rule={rule}
              onChange={(replacement) => onChange(parseRules(group, index, replacement))}
            />
          )}
          <button type="button" onClick={() => onChange(parseRules(group, index, null))}>
            Remove rule
          </button>
        </div>
      ))}
      <div className="row wrap">
        <button
          type="button"
          onClick={() =>
            onChange({
              ...group,
              rules: [...group.rules, { field: 'age', op: 'gte', value: 18, label: { en: '', hi: '' } }],
            })
          }
        >
          Add criterion
        </button>
        <button
          type="button"
          onClick={() => onChange({ ...group, rules: [...group.rules, { operator: 'or', rules: [] }] })}
        >
          Add nested group
        </button>
      </div>
    </div>
  )
}

function RuleEditor({ rule, onChange }) {
  const [invalid, setInvalid] = useState(false)
  const confirmation = rule.field === 'source_checks'
  return (
    <div className="form-grid">
      <label>
        Profile field
        <select
          value={rule.field}
          onChange={(event) => {
            const field = event.target.value
            onChange(
              field === 'source_checks'
                ? { ...rule, field, op: 'eq', value: true, check_key: rule.check_key ?? '' }
                : { ...rule, field, check_key: null },
            )
          }}
        >
          <option value="source_checks">Confirmation from official eligibility criteria</option>
          {fields.map(([key, title]) => (
            <option key={key} value={key}>
              {title}
            </option>
          ))}
        </select>
      </label>
      {confirmation && (
        <label>
          Unique confirmation key
          <input
            required
            pattern="[a-z](?:[a-z0-9]|-){2,99}"
            value={rule.check_key ?? ''}
            onChange={(event) => onChange({ ...rule, check_key: event.target.value })}
          />
        </label>
      )}
      <label>
        Operator
        <select
          disabled={confirmation}
          value={rule.op}
          onChange={(event) => onChange({ ...rule, op: event.target.value, value: null })}
        >
          {['eq', 'in', 'between', 'lte', 'gte', 'gt', 'exists', 'not_in'].map((op) => (
            <option key={op}>{op}</option>
          ))}
        </select>
      </label>
      <label>
        Value as JSON
        <input
          key={`${rule.op}:${confirmation}`}
          disabled={confirmation}
          defaultValue={JSON.stringify(rule.value ?? null)}
          aria-invalid={invalid}
          onChange={(event) => {
            try {
              const value = JSON.parse(event.target.value)
              setInvalid(false)
              onChange({ ...rule, value })
            } catch {
              setInvalid(true)
              event.target.setCustomValidity('Enter a valid JSON value.')
            }
            if (event.target.value.trim()) {
              try {
                JSON.parse(event.target.value)
                event.target.setCustomValidity('')
              } catch {
                /* validation stays active */
              }
            }
          }}
        />
      </label>
      {['en', 'hi'].map((lang) => (
        <label key={lang}>
          Criterion description ({lang})
          <input
            required
            value={rule.label[lang]}
            onChange={(event) =>
              onChange({ ...rule, label: { ...rule.label, [lang]: event.target.value } })
            }
          />
        </label>
      ))}
    </div>
  )
}

export default function Admin() {
  const { session, refreshCatalog } = useApp()
  const authorized = session?.user.role === 'admin'
  const [entries, setEntries] = useState([])
  const [reports, setReports] = useState([])
  const [stale, setStale] = useState([])
  const [form, setForm] = useState('')
  const [history, setHistory] = useState([])
  const [error, setError] = useState('')
  const [analytics, setAnalytics] = useState(null)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function refresh() {
    const [rows, queue, old, metrics] = await Promise.all(
      ['/schemes', '/reports', '/stale', '/analytics'].map((path) =>
        api(`/admin${path}`, { auth: true }),
      ),
    )
    setEntries(rows)
    setReports(queue)
    setStale(old)
    setAnalytics(metrics)
  }

  useEffect(() => {
    if (authorized) refresh().catch((problem) => setError(problem.message))
  }, [authorized])

  async function run(work) {
    setError('')
    setMessage('')
    setBusy(true)
    try {
      await work()
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  if (!authorized)
    return (
      <main className="wide page empty">
        <Link to="/account">Sign in with an administrator account.</Link>
      </main>
    )

  let draft = null
  try {
    draft = JSON.parse(form)
  } catch {
    /* An incomplete draft stays editable. */
  }
  function save(event) {
    event.preventDefault()
    run(async () => {
      const content = JSON.parse(form)
      await api(`/admin/schemes/${encodeURIComponent(content.id)}`, {
        method: 'PUT',
        auth: true,
        body: content,
      })
      await Promise.all([refresh(), refreshCatalog()])
      setMessage('Scheme saved.')
    })
  }

  return (
    <main className="wide page">
      <h1>Content administration</h1>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {message && <p role="status">{message}</p>}
      <div className="detail-layout">
        <section className="panel">
          <h2>Scheme editor</h2>
          <form onSubmit={save}>
            {draft?.name && (
              <div className="form-grid">
                <label>
                  English name
                  <input
                    required
                    value={draft.name.en}
                    onChange={(event) =>
                      setForm(
                        JSON.stringify(
                          { ...draft, name: { ...draft.name, en: event.target.value } },
                          null,
                          2,
                        ),
                      )
                    }
                  />
                </label>
                <label>
                  Hindi name
                  <input
                    required
                    value={draft.name.hi}
                    onChange={(event) =>
                      setForm(
                        JSON.stringify(
                          { ...draft, name: { ...draft.name, hi: event.target.value } },
                          null,
                          2,
                        ),
                      )
                    }
                  />
                </label>
                {[
                  ['official_url', 'Official application URL', 'url'],
                  ['source_url', 'Official source URL', 'url'],
                  ['last_verified', 'Source review date', 'date'],
                ].map(([field, title, type]) => (
                  <label key={field}>
                    {title}
                    <input
                      required
                      type={type}
                      value={draft[field] ?? ''}
                      onChange={(event) =>
                        setForm(JSON.stringify({ ...draft, [field]: event.target.value }, null, 2))
                      }
                    />
                  </label>
                ))}
              </div>
            )}
            <label>
              Scheme record (JSON)
              <textarea
                required
                value={form}
                rows={15}
                onChange={(event) => setForm(event.target.value)}
              />
            </label>
            {draft?.rules?.rules && (
              <RuleBuilder
                key={draft.id}
                group={draft.rules}
                onChange={(rules) => setForm(JSON.stringify({ ...draft, rules }, null, 2))}
              />
            )}
            <button className="primary" disabled={busy}>
              Save scheme
            </button>
          </form>
          <h2>Version history</h2>
          {history.map((row) => (
            <button key={row.revision} onClick={() => setForm(JSON.stringify(row.content, null, 2))}>
              Revision {row.revision}
              {row.archived ? ' (archived)' : ''}
            </button>
          ))}
        </section>
        <div className="stack">
          <section className="panel">
            <h2>Catalog</h2>
            {entries.map((row) => (
              <div className="profile-row" key={row.id}>
                <button
                  onClick={() => {
                    setForm(JSON.stringify(row.content, null, 2))
                    run(async () =>
                      setHistory(await api(`/admin/schemes/${row.id}/versions`, { auth: true })),
                    )
                  }}
                >
                  {row.content.name.en}
                </button>
                <button
                  disabled={busy || row.archived}
                  onClick={() =>
                    run(async () => {
                      await api(`/admin/schemes/${row.id}/archive`, { auth: true, method: 'POST' })
                      await Promise.all([refresh(), refreshCatalog()])
                    })
                  }
                >
                  Archive
                </button>
              </div>
            ))}
            <div className="row wrap">
              {['json', 'csv'].map((format) => (
                <button
                  key={format}
                  onClick={() =>
                    run(async () =>
                      download(
                        `schemesathi-catalog.${format}`,
                        await api(`/admin/export?format=${format}`, { auth: true }),
                      ),
                    )
                  }
                >
                  Export {format.toUpperCase()}
                </button>
              ))}
            </div>
            <label>
              Import a JSON or CSV catalog
              <input
                type="file"
                accept=".json,.csv,application/json,text/csv"
                onChange={(event) => {
                  const file = event.target.files[0]
                  if (file)
                    run(async () => {
                      const text = await file.text()
                      const csv = file.name.toLowerCase().endsWith('.csv')
                      const result = await api(csv ? '/admin/import/csv' : '/admin/import', {
                        auth: true,
                        method: 'POST',
                        body: csv ? { csv_text: text } : JSON.parse(text),
                      })
                      await Promise.all([refresh(), refreshCatalog()])
                      setMessage(`Imported ${result.imported} schemes.`)
                    })
                  event.target.value = ''
                }}
              />
            </label>
          </section>
          <section className="panel">
            <h2>Outdated-detail queue</h2>
            {reports.length ? (
              reports.map((row) => (
                <div key={row.id}>
                  <p>
                    {row.scheme_id} · {row.message}
                  </p>
                  <button
                    disabled={row.reviewed || busy}
                    onClick={() =>
                      run(async () => {
                        await api(`/admin/reports/${row.id}/review`, { auth: true, method: 'POST' })
                        await refresh()
                      })
                    }
                  >
                    {row.reviewed ? 'Reviewed' : 'Mark reviewed'}
                  </button>
                </div>
              ))
            ) : (
              <p>No reports yet.</p>
            )}
          </section>
          <section className="panel">
            <h2>Source reviews older than 90 days</h2>
            {stale.length ? (
              <ul>
                {stale.map((row) => (
                  <li key={row.id}>
                    {row.name.en} · {row.last_verified}
                  </li>
                ))}
              </ul>
            ) : (
              <p>No stale entries.</p>
            )}
          </section>
        </div>
      </div>
      {analytics && (
        <section className="panel mt-4">
          <h2>Catalog activity</h2>
          <p>
            {analytics.evaluations} confirmed profile evaluations ·{' '}
            {analytics.match_rate === null
              ? 'Match rate pending'
              : `${analytics.match_rate}% with a potential match`}
          </p>
          {analytics.profile_types.length > 0 && (
            <>
              <h3>Profile types</h3>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={analytics.profile_types} accessibilityLayer>
                  <XAxis dataKey="name" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#466f51" />
                </BarChart>
              </ResponsiveContainer>
            </>
          )}
          {analytics.top_schemes.length > 0 && (
            <>
              <h3>Top search results</h3>
              <ol>
                {analytics.top_schemes.map((row) => (
                  <li key={row.id}>
                    {entries.find((entry) => entry.id === row.id)?.content.name.en ?? row.id} ·{' '}
                    {row.count}
                  </li>
                ))}
              </ol>
            </>
          )}
        </section>
      )}
    </main>
  )
}
