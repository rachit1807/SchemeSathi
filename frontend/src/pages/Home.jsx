import {
  ArrowDownRight,
  ArrowRight,
  Compass,
  FileCheck2,
  GraduationCap,
  MapPin,
  Search,
  ShieldCheck,
  Sprout,
} from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { categoryIcons, FraudAlert, LoadState, SchemeCard, VoiceButton } from '../components/common'
import { useApp } from '../services/context'
import { api } from '../services/api'
import { sensitiveInput } from '../services/fields'

export function SearchBox({ initial = '', onSearch }) {
  const { t, local } = useApp()
  const [value, setValue] = useState(initial)
  const [error, setError] = useState('')
  const [example, setExample] = useState(0)
  const examples = [
    local('Try “B.Tech student from UP”', 'जैसे “यूपी से बी.टेक छात्रा”'),
    local('Try “PM-KISAN”', 'जैसे “पीएम-किसान”'),
    local('Try “pension for a widow”', 'जैसे “विधवा पेंशन”'),
  ]
  useEffect(() => {
    const timer = window.setInterval(() => setExample((previous) => (previous + 1) % 3), 5500)
    return () => window.clearInterval(timer)
  }, [])
  return (
    <>
      <form
        className="search-box"
        onSubmit={(event) => {
          event.preventDefault()
          if (sensitiveInput(value)) {
            setError(
              local(
                'Remove identification, bank account and verification numbers.',
                'पहचान, बैंक खाता और सत्यापन नंबर हटाएँ।',
              ),
            )
            return
          }
          setError('')
          onSearch(value.trim())
        }}
      >
        <Search size={21} aria-hidden="true" />
        <input
          aria-label={t('search')}
          placeholder={examples[example]}
          value={value}
          maxLength={500}
          onChange={(event) => setValue(event.target.value)}
        />
        <VoiceButton onText={setValue} />
        <button className="primary">
          {t('search')} <ArrowRight size={18} />
        </button>
      </form>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </>
  )
}

function DiscoveryArt() {
  const { local } = useApp()
  return (
    <div className="discovery-art" aria-hidden="true">
      <svg className="contours" viewBox="0 0 500 400" fill="none" preserveAspectRatio="xMidYMid slice">
        <defs>
          <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
            <path d="M28 0H0v28" stroke="#c5d3b7" strokeWidth="0.8" />
          </pattern>
        </defs>
        <path fill="url(#grid)" d="M0 0h500v400H0z" />
        <circle cx="254" cy="203" r="143" stroke="#b5c6ac" />
        <circle cx="254" cy="203" r="113" stroke="#b5c6ac" />
        <circle cx="254" cy="203" r="78" stroke="#b5c6ac" />
        <path
          d="M254 45v317M96 203h316M144 92l220 220m0-220L144 312"
          stroke="#bacab0"
          strokeDasharray="3 6"
        />
        <path d="m303 128-20 103-79 53 20-103z" fill="#fffdf0" stroke="#294e39" strokeWidth="2" />
        <path d="m303 128-20 103-30-24z" fill="#ee7445" stroke="#963b22" strokeWidth="1.3" />
        <path d="m303 128-50 79-29-26z" fill="#f9a177" />
        <path d="m204 284 49-77 30 24z" fill="#45674a" />
        <circle cx="253" cy="207" r="8" fill="#fff9e7" stroke="#2e533c" strokeWidth="2" />
        <text x="251" y="72" fill="#44604b" letterSpacing="3" fontSize="12" fontFamily="sans-serif">
          N
        </text>
        <path d="M88 124v16m-8-8h16m306 160v16m-8-8h16" stroke="#c66036" strokeWidth="2" />
      </svg>
      <div className="art-chip art-study">
        <GraduationCap size={19} />
        {local('Scholarships', 'छात्रवृत्तियाँ')}
      </div>
      <div className="art-chip art-farm">
        <Sprout size={18} />
        {local('Farmer support', 'किसान सहायता')}
      </div>
      <div className="art-chip art-pension">
        <ShieldCheck size={18} />
        {local('Social security', 'सामाजिक सुरक्षा')}
      </div>
    </div>
  )
}

export default function Home() {
  const { t, tx, local, catalog, meta } = useApp()
  const navigate = useNavigate()
  const [discovery, setDiscovery] = useState({ trending: [], recent: [] })
  useEffect(() => {
    let live = true
    api('/discover')
      .then((data) => {
        if (live) setDiscovery(data)
      })
      .catch(() => {})
    return () => {
      live = false
    }
  }, [])
  const recent = discovery.recent.map((id) => catalog.find((row) => row.id === id)).filter(Boolean)
  const trending = discovery.trending.map((id) => catalog.find((row) => row.id === id)).filter(Boolean)
  const soon = catalog
    .filter((row) => row.window === 'closing-soon')
    .sort((a, b) => a.deadline.localeCompare(b.deadline))
    .slice(0, 3)
  const life = [
    ['Starting college', 'कॉलेज की शुरुआत', 'scholarship'],
    ['Becoming a parent', 'माता-पिता बनना', 'women'],
    ['Farming season', 'खेती का मौसम', 'farmer'],
    ['Starting a business', 'व्यवसाय शुरू करना', 'business'],
    ['Planning retirement', 'सेवानिवृत्ति की योजना', 'pension'],
  ]
  const quick = [
    ['PM-KISAN', 'पीएम-किसान', 'PM Kisan'],
    ['Scholarships', 'छात्रवृत्तियाँ', 'scholarship'],
    ['Pensions', 'पेंशन', 'pension'],
  ]
  const search = (value) => navigate('/find', { state: value ? { query: value } : null })
  return (
    <>
      <section className="hero wide">
        <div className="hero-content">
          <p className="eyebrow hero-label">
            <MapPin size={16} />
            {local('A practical guide to schemes in India', 'भारत में सरकारी योजनाओं की जानकारी')}
          </p>
          <h1>
            {local('Find the support', 'वह सहायता खोजें')}{' '}
            <em>{local('you may qualify for.', 'जिसके लिए आप पात्र हो सकते हैं।')}</em>
          </h1>
          <p className="hero-copy">
            {local(
              'Explore government schemes and scholarships, check what you may qualify for, and prepare to apply through official portals.',
              'सरकारी योजनाएँ और छात्रवृत्तियाँ देखें, पात्रता समझें और आधिकारिक पोर्टल पर आवेदन की तैयारी करें।',
            )}
          </p>
          <SearchBox onSearch={search} />
          <div className="quick-links">
            <span>{local('Popular searches', 'लोकप्रिय खोज')}</span>
            {quick.map(([en, hi, value]) => (
              <button key={value} onClick={() => search(value)}>
                {local(en, hi)}
              </button>
            ))}
          </div>
          <Link className="button outline wizard-cta" to="/wizard">
            <Compass size={18} />
            {t('wizard')} <ArrowRight size={16} />
          </Link>
        </div>
        <DiscoveryArt />
      </section>
      {catalog.length > 0 && (
        <section className="wide section">
          <div
            className="row wrap quick-links"
            aria-label={local('Catalog coverage', 'योजना सूची का विस्तार')}
          >
            <span>{local(`${catalog.length} schemes`, `${catalog.length} योजनाएँ`)}</span>
            <span>
              {local(
                `${new Set(catalog.map((row) => row.state).filter(Boolean)).size} states with state-specific entries`,
                `${new Set(catalog.map((row) => row.state).filter(Boolean)).size} राज्यों की राज्य-स्तरीय योजनाएँ`,
              )}
            </span>
            <Link to="/states">{local('Browse by state', 'राज्य के अनुसार देखें')}</Link>
          </div>
          <h2>{local('Browse by life situation', 'जीवन की स्थिति के अनुसार देखें')}</h2>
          <div className="row wrap">
            {life.map(([en, hi, category]) => (
              <Link className="button outline" key={category} to={`/find?category=${category}`}>
                {local(en, hi)}
              </Link>
            ))}
          </div>
        </section>
      )}
      {soon.length > 0 && (
        <section className="wide section">
          <div className="panel">
            <div className="section-heading">
              <h2>{t('closing-soon')}</h2>
              <Link to="/find?window=closing-soon">{t('seeAll')}</Link>
            </div>
            <ul>
              {soon.map((row) => (
                <li key={row.id}>
                  <Link to={`/schemes/${row.id}`}>{tx(row.name)}</Link> <time>{row.deadline}</time>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}
      <section className="wide section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">{local('Browse schemes', 'योजनाएँ देखें')}</p>
            <h2>{t('categories')}</h2>
          </div>
          <Link to="/find">
            {t('seeAll')} <ArrowDownRight size={17} />
          </Link>
        </div>
        <LoadState>
          <div className="category-grid">
            {Object.entries(meta.categories)
              .filter(([key]) => catalog.some((row) => row.categories.includes(key)))
              .map(([key, label]) => {
                const Icon = categoryIcons[key]
                return (
                  <Link className="category-card" key={key} to={`/find?category=${key}`}>
                    <span className={`category-icon ${key}`}>{Icon && <Icon size={23} />}</span>
                    <strong>{tx(label)}</strong>
                    <ArrowRight size={16} />
                  </Link>
                )
              })}
          </div>
        </LoadState>
      </section>
      <section className="wide section">
        <div className="section-heading">
          <h2>{t('featured')}</h2>
          <Link to="/find">
            {t('seeAll')} <ArrowRight size={17} />
          </Link>
        </div>
        <LoadState>
          <div className="scheme-grid">
            {catalog.slice(0, 3).map((row) => (
              <SchemeCard key={row.id} scheme={row} />
            ))}
          </div>
        </LoadState>
      </section>
      {[
        [local('Trending schemes', 'लोकप्रिय योजनाएँ'), trending],
        [local('Recently reviewed', 'हाल में जाँची गई योजनाएँ'), recent],
      ]
        .filter(([, rows]) => rows.length)
        .map(([heading, rows]) => (
          <section className="wide section" key={heading}>
            <h2>{heading}</h2>
            <div className="scheme-grid">
              {rows.slice(0, 3).map((row) => (
                <SchemeCard key={row.id} scheme={row} />
              ))}
            </div>
          </section>
        ))}
      <section className="wide section">
        <h2>{local('From search to application', 'खोज से आवेदन तक')}</h2>
        <div className="steps-grid">
          {[
            [
              Search,
              'Describe what you need',
              'अपनी ज़रूरत बताएं',
              'Search by name or answer a few optional questions.',
              'नाम से खोजें या कुछ वैकल्पिक प्रश्नों के जवाब दें।',
            ],
            [
              FileCheck2,
              'Check your match',
              'अपना मिलान देखें',
              'Learn which criteria you meet and which answers are missing.',
              'जानें कि कौन-सी शर्तें पूरी हैं और कौन-से उत्तर बाकी हैं।',
            ],
            [
              ArrowRight,
              'Prepare to apply',
              'आवेदन की तैयारी करें',
              'Review documents and continue on the official portal.',
              'दस्तावेज़ों की सूची देखें और आधिकारिक पोर्टल पर जाएँ।',
            ],
          ].map(([Icon, title, titleHi, copy, copyHi]) => (
            <article className="panel" key={title}>
              <Icon size={26} />
              <h3>{local(title, titleHi)}</h3>
              <p>{local(copy, copyHi)}</p>
            </article>
          ))}
        </div>
        <FraudAlert />
        <div className="faq">
          <h2>{local('Common questions', 'सामान्य प्रश्न')}</h2>
          <details>
            <summary>
              {local('Does SchemeSathi submit my application?', 'क्या स्कीमसाथी मेरा आवेदन जमा करता है?')}
            </summary>
            <p>
              {local(
                'Submit applications directly on the official government portal or through the process it lists.',
                'आवेदन आधिकारिक सरकारी पोर्टल या उसके बताए गए माध्यम से जमा करें।',
              )}
            </p>
          </details>
          <details>
            <summary>
              {local('Who makes the final eligibility decision?', 'पात्रता का अंतिम निर्णय कौन करता है?')}
            </summary>
            <p>
              {local(
                'The department that runs the scheme reviews applications and makes the final decision.',
                'योजना चलाने वाला विभाग आवेदन की समीक्षा करके अंतिम निर्णय लेता है।',
              )}
            </p>
          </details>
        </div>
      </section>
    </>
  )
}
