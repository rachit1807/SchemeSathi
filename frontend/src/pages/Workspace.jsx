import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { CalendarDays, Download, List, PanelsTopLeft } from 'lucide-react'
import { SchemeCard } from '../components/common'
import { api, download, setSession } from '../services/api'
import { useApp } from '../services/context'
import { sensitiveInput } from '../services/fields'

const stages = [
  ['interested', 'Interested', 'रुचि है'],
  ['collecting', 'Collecting documents', 'दस्तावेज़ जुटा रहे हैं'],
  ['applied', 'Applied', 'आवेदन किया'],
  ['review', 'Under review', 'समीक्षा में'],
  ['approved', 'Approved', 'स्वीकृत'],
  ['rejected', 'Rejected', 'अस्वीकृत'],
]

export function Saved() {
  const { activity, catalog, patchActivity, local, tx, t, session, setNotice } = useApp()
  const schemes = catalog.filter((row) => activity[row.id]?.saved)
  const docs = new Map()
  schemes.forEach((scheme) =>
    scheme.documents.forEach((document) => {
      if (!docs.has(document.id)) docs.set(document.id, { document, schemes: [] })
      docs.get(document.id).schemes.push(scheme)
    }),
  )
  const complete = (data) =>
    data.schemes.every((scheme) => activity[scheme.id]?.documents?.includes(data.document.id))
  const done = [...docs.values()].filter(complete).length
  async function tick(data, checked) {
    try {
      await Promise.all(
        data.schemes.map((scheme) => {
          const keys = new Set(activity[scheme.id]?.documents ?? [])
          if (checked) keys.add(data.document.id)
          else keys.delete(data.document.id)
          return patchActivity(scheme.id, { documents: [...keys] })
        }),
      )
    } catch (error) {
      setNotice(error.message)
    }
  }
  return (
    <main className="wide page">
      <h1>{t('saved')}</h1>
      {!session && (
        <p className="muted">
          {local('Guest changes last for this visit.', 'अतिथि की जानकारी इस विज़िट तक रहती है।')}{' '}
          <Link to="/account">{t('login')}</Link>
        </p>
      )}
      {!schemes.length ? (
        <div className="empty">
          <p>{local('You haven’t saved any schemes yet.', 'आपने अभी कोई योजना सहेजी नहीं है।')}</p>
          <Link className="button primary" to="/find">
            {t('find')}
          </Link>
        </div>
      ) : (
        <>
          <div className="scheme-grid">
            {schemes.map((scheme) => (
              <SchemeCard key={scheme.id} scheme={scheme} />
            ))}
          </div>
          <section className="panel section">
            <h2>{t('documents')}</h2>
            <div className="row">
              <progress max={Math.max(docs.size, 1)} value={done} aria-label={t('documents')} />
              <span>
                {done}/{docs.size}
              </span>
            </div>
            {[...docs.values()].map((data) => (
              <label className="doc" key={data.document.id}>
                <input
                  type="checkbox"
                  checked={complete(data)}
                  onChange={(event) => tick(data, event.target.checked)}
                />
                <span>
                  <strong>{tx(data.document.label)}</strong>
                  <small>{data.schemes.map((scheme) => tx(scheme.name)).join(' · ')}</small>
                </span>
              </label>
            ))}
          </section>
        </>
      )}
    </main>
  )
}

function TrackerCard({ scheme, record }) {
  const { local, tx, patchActivity, setNotice } = useApp()
  const [note, setNote] = useState(record.note ?? '')
  const [reference, setReference] = useState(record.reference ?? '')
  const [date, setDate] = useState(record.applied_date ?? '')
  const [busy, setBusy] = useState(false)
  async function save(event) {
    event.preventDefault()
    if (sensitiveInput(note) || sensitiveInput(reference)) {
      setNotice(local('Remove sensitive numbers from the note.', 'नोट से संवेदनशील नंबर हटाएँ।'))
      return
    }
    setBusy(true)
    try {
      await patchActivity(scheme.id, {
        note,
        reference: reference.trim() || null,
        applied_date: date || null,
      })
      setNotice(local('Tracker entry updated.', 'ट्रैकर अपडेट हुआ।'))
    } catch (error) {
      setNotice(error.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <article
      className="tracker-card"
      draggable
      onDragStart={(event) => event.dataTransfer.setData('text/plain', scheme.id)}
    >
      <Link to={`/schemes/${scheme.id}`}>{tx(scheme.name)}</Link>
      <label>
        {local('Stage', 'चरण')}
        <select
          value={record.status}
          onChange={(event) =>
            patchActivity(scheme.id, { status: event.target.value }).catch((error) =>
              setNotice(error.message),
            )
          }
        >
          {stages.map(([key, en, hi]) => (
            <option key={key} value={key}>
              {local(en, hi)}
            </option>
          ))}
        </select>
      </label>
      <details>
        <summary>{local('Notes and timeline', 'नोट और समयरेखा')}</summary>
        <form onSubmit={save}>
          <label>
            {local('Date applied', 'आवेदन की तारीख')}
            <input type="date" value={date} onChange={(event) => setDate(event.target.value)} />
          </label>
          <label>
            {local('Notes without identification or account numbers', 'पहचान या खाता नंबर के बिना नोट')}
            <textarea value={note} maxLength={500} onChange={(event) => setNote(event.target.value)} />
          </label>
          <label>
            {local(
              'Optional private label without government, bank or tracking numbers',
              'सरकारी, बैंक या ट्रैकिंग नंबर के बिना वैकल्पिक निजी लेबल',
            )}
            <input
              value={reference}
              maxLength={100}
              onChange={(event) => setReference(event.target.value)}
            />
          </label>
          <button disabled={busy}>{local('Save application details', 'आवेदन विवरण सहेजें')}</button>
        </form>
        <ol>
          {record.history?.map((entry, index) => {
            const stage = stages.find((row) => row[0] === entry.status)
            return (
              <li key={index}>
                {stage && local(stage[1], stage[2])} · {new Date(entry.at).toLocaleDateString()}
              </li>
            )
          })}
        </ol>
      </details>
    </article>
  )
}

function DeadlineCalendar({ upcoming }) {
  const { lang, local, tx } = useApp()
  const today = new Date()
  const [month, setMonth] = useState(() => new Date(today.getFullYear(), today.getMonth(), 1))
  const year = month.getFullYear()
  const index = month.getMonth()
  const length = new Date(year, index + 1, 0).getDate()
  const offset = (month.getDay() + 6) % 7
  function shift(amount) {
    setMonth(new Date(year, index + amount, 1))
  }
  return (
    <section className="panel">
      <div className="section-heading">
        <button onClick={() => shift(-1)}>{local('Previous month', 'पिछला महीना')}</button>
        <h2>{new Intl.DateTimeFormat(lang, { month: 'long', year: 'numeric' }).format(month)}</h2>
        <button onClick={() => shift(1)}>{local('Next month', 'अगला महीना')}</button>
      </div>
      <div className="calendar">
        {Array.from({ length: 7 }, (_, day) => (
          <strong key={day}>
            {new Intl.DateTimeFormat(lang, { weekday: 'short' }).format(new Date(2026, 0, 5 + day))}
          </strong>
        ))}
        {Array.from({ length: offset }, (_, day) => (
          <span key={`empty-${day}`} />
        ))}
        {Array.from({ length }, (_, day) => {
          const date = `${year}-${String(index + 1).padStart(2, '0')}-${String(day + 1).padStart(2, '0')}`
          return (
            <div key={date}>
              <time dateTime={date}>{day + 1}</time>
              {upcoming
                .filter((row) => row.deadline === date)
                .map((row) => (
                  <Link key={row.id} to={`/schemes/${row.id}`}>
                    {tx(row.name)}
                  </Link>
                ))}
            </div>
          )
        })}
      </div>
    </section>
  )
}

export function Tracker() {
  const { catalog, activity, session, patchActivity, local, tx, t, setNotice } = useApp()
  const [view, setView] = useState('board')
  const [deadlines, setDeadlines] = useState({ reminders: [], upcoming: [] })
  const [error, setError] = useState('')
  const email = session?.user.email
  const saved = Object.values(activity)
    .filter((row) => row.saved)
    .map((row) => row.scheme_id)
    .sort()
    .join(',')
  useEffect(() => {
    let alive = true
    if (email)
      api('/reminders', { auth: true })
        .then((data) => {
          if (alive) setDeadlines(data)
        })
        .catch((problem) => {
          if (alive) setError(problem.message)
        })
    return () => {
      alive = false
    }
  }, [email, saved])
  const entries = catalog.filter((scheme) => activity[scheme.id]?.status)
  const guestDeadlines = catalog.filter(
    (row) =>
      activity[row.id]?.saved &&
      ['open', 'closing-soon'].includes(row.window) &&
      /^\d{4}-\d{2}-\d{2}$/.test(row.deadline ?? ''),
  )
  const upcoming = session ? deadlines.upcoming : guestDeadlines
  function move(event, stage) {
    event.preventDefault()
    const id = event.dataTransfer.getData('text/plain')
    if (entries.some((scheme) => scheme.id === id))
      patchActivity(id, { status: stage }).catch((problem) => setNotice(problem.message))
  }
  return (
    <main className="wide page">
      <div className="section-heading">
        <h1>{t('tracker')}</h1>
        <div className="row wrap">
          <button aria-pressed={view === 'board'} onClick={() => setView('board')}>
            <PanelsTopLeft size={17} />
            {local('Board', 'बोर्ड')}
          </button>
          <button aria-pressed={view === 'list'} onClick={() => setView('list')}>
            <List size={17} />
            {local('Deadlines', 'अंतिम तिथियाँ')}
          </button>
          <button aria-pressed={view === 'calendar'} onClick={() => setView('calendar')}>
            <CalendarDays size={17} />
            {local('Calendar', 'कैलेंडर')}
          </button>
        </div>
      </div>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {email &&
        deadlines.reminders.map((row) => (
          <p className="panel" key={row.id}>
            {tx(row.name)} · {local(`Due in ${row.days} days`, `${row.days} दिन शेष`)}
          </p>
        ))}
      {view === 'board' && (
        <>
          {!entries.length && (
            <p className="muted">
              {local(
                'Add a scheme to your tracker from its details page.',
                'योजना के विवरण पृष्ठ से इसे ट्रैकर में जोड़ें।',
              )}{' '}
              <Link to="/find">{t('find')}</Link>
            </p>
          )}
          <div className="kanban">
            {stages.map(([key, en, hi]) => (
              <section
                key={key}
                onDragOver={(event) => event.preventDefault()}
                onDrop={(event) => move(event, key)}
              >
                <h2>{local(en, hi)}</h2>
                {entries
                  .filter((scheme) => activity[scheme.id].status === key)
                  .map((scheme) => (
                    <TrackerCard key={scheme.id} scheme={scheme} record={activity[scheme.id]} />
                  ))}
              </section>
            ))}
          </div>
        </>
      )}
      {view === 'calendar' && <DeadlineCalendar upcoming={upcoming} />}
      {view === 'list' && (
        <section className="panel">
          <h2>{local('Upcoming deadlines for saved schemes', 'सहेजी गई योजनाओं की आगामी तारीखें')}</h2>
          {upcoming.length ? (
            <ul>
              {upcoming.map((row) => (
                <li key={row.id}>
                  <Link to={`/schemes/${row.id}`}>{tx(row.name)}</Link> · <time>{row.deadline}</time>
                </li>
              ))}
            </ul>
          ) : (
            <p>
              {local(
                'No confirmed upcoming deadlines for your saved schemes.',
                'आपकी सहेजी गई योजनाओं की कोई पुष्ट आगामी अंतिम तिथि नहीं है।',
              )}
            </p>
          )}
        </section>
      )}
      {view !== 'board' && session && (
        <button
          className="calendar-export"
          onClick={() =>
            api('/calendar.ics', { auth: true })
              .then((file) => download('schemesathi.ics', file))
              .catch((problem) => setError(problem.message))
          }
        >
          <Download size={17} />
          {local('Export calendar', 'कैलेंडर निर्यात करें')}
        </button>
      )}
    </main>
  )
}

export function Account() {
  const { session, local, t, profile, recommend, setNotice } = useApp()
  const navigate = useNavigate()
  const [mode, setMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [label, setLabel] = useState('')
  const [profiles, setProfiles] = useState([])
  const [editing, setEditing] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [confirmDelete, setConfirmDelete] = useState(false)
  const userEmail = session?.user.email

  useEffect(() => {
    let alive = true
    if (userEmail)
      api('/profiles', { auth: true })
        .then((rows) => {
          if (alive) setProfiles(rows)
        })
        .catch((problem) => {
          if (alive) setError(problem.message)
        })
    return () => {
      alive = false
    }
  }, [userEmail])

  async function run(callback) {
    setBusy(true)
    setError('')
    try {
      await callback()
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  function authenticate(event) {
    event.preventDefault()
    run(async () => {
      const value = await api(`/auth/${mode}`, { method: 'POST', body: { email, password } })
      setSession(value)
      setPassword('')
    })
  }

  function saveProfile(event) {
    event.preventDefault()
    run(async () => {
      const row = await api(editing ? `/profiles/${editing}` : '/profiles', {
        method: editing ? 'PUT' : 'POST',
        auth: true,
        body: { label, answers: profile },
      })
      setProfiles((previous) => [...previous.filter((item) => item.id !== row.id), row])
      setLabel('')
      setEditing(null)
      setNotice(local('Profile saved.', 'प्रोफ़ाइल सहेजी गई।'))
    })
  }

  function signOut() {
    run(async () => {
      await api('/auth/logout', { auth: true, method: 'POST' })
      setSession(null)
      setProfiles([])
    })
  }

  return (
    <main className="wide page">
      <section className="panel account">
        <h1>
          {session
            ? t('profile')
            : mode === 'login'
              ? t('login')
              : local('Create an account', 'खाता बनाएँ')}
        </h1>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {!session ? (
          <>
            <p>
              {local(
                'Sign in to keep profiles, checklists and application progress across visits.',
                'प्रोफ़ाइल, दस्तावेज़ सूची और आवेदन की प्रगति सहेजने के लिए साइन इन करें।',
              )}
            </p>
            <form onSubmit={authenticate}>
              <label>
                {local('Email', 'ईमेल')}
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  autoComplete="email"
                />
              </label>
              <label>
                {local('Password', 'पासवर्ड')}
                <input
                  type="password"
                  required
                  minLength={10}
                  maxLength={72}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                />
              </label>
              <button className="primary" disabled={busy}>
                {mode === 'login' ? t('login') : local('Register', 'पंजीकरण करें')}
              </button>
            </form>
            <button
              className="text-button"
              onClick={() => {
                setError('')
                setMode(mode === 'login' ? 'register' : 'login')
              }}
            >
              {mode === 'login' ? local('Create an account', 'खाता बनाएँ') : t('login')}
            </button>
          </>
        ) : (
          <>
            <div className="section-heading">
              <p>{userEmail}</p>
              <button disabled={busy} onClick={signOut}>
                {local('Sign out', 'साइन आउट')}
              </button>
            </div>
            <h2>{local('Saved profiles', 'सहेजी गई प्रोफ़ाइल')}</h2>
            <p>
              {local(
                'Use the questionnaire for yourself or a family member and save the answers under a label.',
                'अपने या परिवार के किसी सदस्य के लिए प्रश्नावली भरें और उत्तर नाम से सहेजें।',
              )}
            </p>
            <Link className="button outline" to="/wizard">
              {t('wizard')}
            </Link>
            {profiles.map((row) => (
              <div className="profile-row" key={row.id}>
                <strong>{row.label}</strong>
                <div className="row wrap">
                  <button
                    disabled={busy}
                    onClick={() =>
                      run(async () => {
                        await recommend(row.answers)
                        navigate('/find')
                      })
                    }
                  >
                    {local('Use profile', 'प्रोफ़ाइल इस्तेमाल करें')}
                  </button>
                  <button
                    disabled={busy}
                    onClick={() =>
                      run(async () => {
                        await recommend(row.answers)
                        setEditing(row.id)
                        setLabel(row.label)
                      })
                    }
                  >
                    {local('Select for update', 'अपडेट के लिए चुनें')}
                  </button>
                  <button
                    disabled={busy}
                    onClick={() =>
                      run(async () => {
                        await api(`/profiles/${row.id}`, { auth: true, method: 'DELETE' })
                        setProfiles((previous) => previous.filter((item) => item.id !== row.id))
                        if (editing === row.id) {
                          setEditing(null)
                          setLabel('')
                        }
                      })
                    }
                  >
                    {local('Remove', 'हटाएँ')}
                  </button>
                </div>
              </div>
            ))}
            <form onSubmit={saveProfile}>
              <label>
                {local('Profile label', 'प्रोफ़ाइल का नाम')}
                <input
                  value={label}
                  required
                  maxLength={70}
                  onChange={(event) => setLabel(event.target.value)}
                  placeholder={local('For example, My profile', 'जैसे, मेरी प्रोफ़ाइल')}
                />
              </label>
              <button disabled={busy || !Object.keys(profile).some((key) => profile[key] !== undefined)}>
                {editing
                  ? local('Update with current answers', 'वर्तमान उत्तरों से अपडेट करें')
                  : local('Save current answers', 'वर्तमान उत्तर सहेजें')}
              </button>
            </form>
            <h2>{t('privacy')}</h2>
            <div className="row wrap">
              <button
                disabled={busy}
                onClick={() =>
                  run(async () =>
                    download('schemesathi-data.json', await api('/account/export', { auth: true })),
                  )
                }
              >
                {local('Export my data', 'मेरा डेटा निर्यात करें')}
              </button>
              <button className="danger" disabled={busy} onClick={() => setConfirmDelete(true)}>
                {local('Delete my account', 'मेरा खाता हटाएँ')}
              </button>
              {session.user.role === 'admin' && (
                <Link to="/admin">{local('Content admin', 'सामग्री प्रबंधन')}</Link>
              )}
            </div>
            {confirmDelete && (
              <section className="fraud" role="alert">
                <div>
                  <p>
                    {local(
                      'This permanently deletes your account, profiles, saved items and feedback.',
                      'इससे खाता, प्रोफ़ाइल, सहेजी योजनाएँ और प्रतिक्रियाएँ स्थायी रूप से हट जाएँगी।',
                    )}
                  </p>
                  <div className="row wrap">
                    <button disabled={busy} onClick={() => setConfirmDelete(false)}>
                      {local('Cancel', 'रद्द करें')}
                    </button>
                    <button
                      className="danger"
                      disabled={busy}
                      onClick={() =>
                        run(async () => {
                          await api('/account', { method: 'DELETE', auth: true })
                          setSession(null)
                          setProfiles([])
                          setConfirmDelete(false)
                        })
                      }
                    >
                      {local('Permanently delete', 'स्थायी रूप से हटाएँ')}
                    </button>
                  </div>
                </div>
              </section>
            )}
          </>
        )}
      </section>
    </main>
  )
}

export function Privacy() {
  const { local, t } = useApp()
  return (
    <main className="wide page">
      <section className="panel account">
        <h1>{t('privacy')}</h1>
        <p>
          {local(
            'A signed-in account stores your email, password hash, named profile answers, saved schemes, checklist ticks, application progress and feedback. Guest answers and activity are held for the current visit.',
            'साइन इन खाते में ईमेल, पासवर्ड हैश, नाम वाली प्रोफ़ाइल, सहेजी योजनाएँ, दस्तावेज़ चिह्न, आवेदन प्रगति और प्रतिक्रियाएँ रहती हैं। अतिथि की जानकारी वर्तमान विज़िट तक रहती है।',
          )}
        </p>
        <p>
          {local(
            'Keep Aadhaar, PAN, bank account numbers, OTPs and documents on the official portal. SchemeSathi needs only checklist ticks to help you prepare.',
            'आधार, पैन, बैंक खाता नंबर, ओटीपी और दस्तावेज़ आधिकारिक पोर्टल पर रखें। स्कीमसाथी को तैयारी के लिए केवल सूची के चिह्न चाहिए।',
          )}
        </p>
        <Link to="/account">{local('Manage or export your data', 'अपना डेटा प्रबंधित या निर्यात करें')}</Link>
      </section>
    </main>
  )
}
