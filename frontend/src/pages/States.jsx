import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, ArrowRight, MapPin } from 'lucide-react'
import { LoadState, SchemeCard } from '../components/common'
import { useApp } from '../services/context'

export function statePath(name) {
  return name.toLowerCase().replaceAll(' ', '-')
}

export default function States() {
  const { slug } = useParams()
  const { catalog, meta, lang, local, t } = useApp()
  const states = Object.entries(meta.states)
  const selected = states.find(([name]) => statePath(name) === slug)
  const regional = selected ? catalog.filter((row) => row.state === selected[0]) : []
  const names = new Set(catalog.map((row) => row.state).filter(Boolean))
  const list = states.sort(
    ([a], [b]) => Number(names.has(b)) - Number(names.has(a)) || a.localeCompare(b),
  )
  return (
    <main className="wide page">
      <LoadState>
        {slug && !selected ? (
          <div className="empty">
            <h1>{local('State or union territory not found', 'राज्य या केंद्र शासित प्रदेश नहीं मिला')}</h1>
            <Link to="/states">{local('State directory', 'राज्य निर्देशिका')}</Link>
          </div>
        ) : selected ? (
          <>
            <Link className="back-link" to="/states">
              <ArrowLeft size={16} />
              {local('State directory', 'राज्य निर्देशिका')}
            </Link>
            <h1>{selected[lang === 'hi' ? 1 : 0]}</h1>
            <p>
              {local(
                `${regional.length} state-specific schemes in the catalog`,
                `सूची में ${regional.length} राज्य-स्तरीय योजनाएँ`,
              )}
            </p>
            {regional.length ? (
              <div className="scheme-grid">
                {regional.map((row) => (
                  <SchemeCard key={row.id} scheme={row} />
                ))}
              </div>
            ) : (
              <div className="empty">
                {local(
                  'The catalog has no state-specific entries here yet. Browse central schemes that may be available in this state.',
                  'सूची में इस राज्य की अपनी योजनाएँ अभी नहीं हैं। इस राज्य में उपलब्ध हो सकने वाली केंद्रीय योजनाएँ देखें।',
                )}
              </div>
            )}
            <Link
              className="button primary mt-4"
              to={`/find?state=${encodeURIComponent(selected[0])}&level=central`}
            >
              {local('See central schemes', 'केंद्रीय योजनाएँ देखें')}
            </Link>
          </>
        ) : (
          <>
            <h1>{local('State and union territory directory', 'राज्य और केंद्र शासित प्रदेश निर्देशिका')}</h1>
            <p>
              {local(
                'Choose a location to browse state programs and find relevant central schemes.',
                'राज्य की योजनाएँ और संबंधित केंद्रीय योजनाएँ देखने के लिए स्थान चुनें।',
              )}
            </p>
            <div className="category-grid">
              {list.map(([name, hindi]) => (
                <Link className="category-card" to={`/states/${statePath(name)}`} key={name}>
                  <span className="category-icon">
                    <MapPin size={21} />
                  </span>
                  <strong>{lang === 'hi' ? hindi : name}</strong>
                  <ArrowRight size={16} />
                </Link>
              ))}
            </div>
            <Link className="button outline mt-4" to="/find">
              {t('seeAll')}
            </Link>
          </>
        )}
      </LoadState>
    </main>
  )
}
