import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import App from './App'
import { AppProvider } from './services/context'
import { api, setSession } from './services/api'

vi.mock('./services/api', async (importer) => ({
  ...(await importer()),
  api: vi.fn(),
}))

const scheme = {
  id: 'pm-kisan',
  name: { en: 'PM-KISAN Samman Nidhi', hi: 'पीएम-किसान सम्मान निधि' },
  department: { en: 'Agriculture Ministry', hi: 'कृषि मंत्रालय' },
  categories: ['farmer'],
  level: 'central',
  state: null,
  window: 'verify-at-source',
  benefits: { en: '₹6,000 per year', hi: '₹6,000 प्रति वर्ष' },
  summary: { en: 'Income support', hi: 'आय सहायता' },
  source_note: { en: 'Check the official portal.', hi: 'सरकारी पोर्टल देखें।' },
  official_url: 'https://pmkisan.gov.in/',
  source_url: 'https://pmkisan.gov.in/',
  last_verified: '2026-12-16',
  rules: {
    operator: 'and',
    rules: [
      {
        field: 'source_checks',
        check_key: 'test-pm-kisan',
        label: { en: 'Meets the official land condition', hi: 'भूमि की सरकारी शर्त पूरी है' },
      },
    ],
  },
  documents: [],
  steps: [],
}

function boot(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppProvider>
        <App />
      </AppProvider>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  localStorage.clear()
  api.mockClear()
  vi.spyOn(window, 'scrollTo').mockImplementation(() => {})
  api.mockImplementation(async (path) => {
    if (path === '/metadata')
      return { states: { Bihar: 'बिहार' }, categories: { farmer: { en: 'Farmers', hi: 'किसान' } } }
    if (path === '/schemes' || path === '/search') return [scheme]
    if (path === '/schemes/pm-kisan') return { ...scheme, reported_applications: 2 }
    if (path === '/extract') return { occupation: 'farmer' }
    if (path === '/recommendations')
      return [{ scheme_id: scheme.id, status: 'likely-eligible', score: 50 }]
    if (path === '/activity')
      return [{ scheme_id: scheme.id, saved: true, status: 'interested', documents: [], history: [] }]
    if (path === '/activity/pm-kisan')
      return { scheme_id: scheme.id, saved: true, status: 'applied', documents: [], history: [] }
    if (path === '/reminders') return { upcoming: [], reminders: [] }
    throw new Error(path)
  })
})

afterEach(() => {
  cleanup()
  setSession(null)
  vi.restoreAllMocks()
})

describe('SchemeSathi primary flows', () => {
  it('allows a guest to answer one question and see personalized matches', async () => {
    boot('/wizard')
    fireEvent.change(screen.getByRole('spinbutton', { name: 'Your age' }), { target: { value: '40' } })
    fireEvent.click(screen.getByRole('button', { name: 'See my matches' }))
    const card = await screen.findByRole('article')
    expect(within(card).getByText('You may be eligible')).toBeTruthy()
    expect(api).toHaveBeenCalledWith('/recommendations', {
      method: 'POST',
      body: { profile: { age: 40 }, record_metrics: true },
    })
  })

  it('lets a guest save a scheme and find it in Saved', async () => {
    boot('/find')
    const card = await screen.findByRole('article')
    fireEvent.click(within(card).getByRole('button', { name: 'Save' }))
    expect(within(card).getByRole('button', { name: 'Saved' }).getAttribute('aria-pressed')).toBe('true')
    fireEvent.click(
      within(screen.getByRole('navigation', { name: 'Main navigation' })).getByText('Saved'),
    )
    expect(await screen.findByRole('heading', { name: 'PM-KISAN Samman Nidhi' })).toBeTruthy()
  })

  it('moves a tracker card using the keyboard-accessible stage control', async () => {
    setSession({ user: { email: 'tracker@example.org' } })
    boot('/tracker')
    const control = await screen.findByRole('combobox', { name: 'Stage' })
    fireEvent.change(control, { target: { value: 'applied' } })
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Stage' }).value).toBe('applied'))
    expect(api).toHaveBeenCalledWith('/activity/pm-kisan', {
      auth: true,
      method: 'PATCH',
      body: { status: 'applied' },
    })
  })
})

it('keeps profile text out of the URL and blocks a sensitive identifier before sending a request', async () => {
  boot('/find')
  const input = screen.getByRole('textbox', { name: 'Search' })
  fireEvent.change(input, { target: { value: 'My PAN is ABCDE1234Z' } })
  fireEvent.click(screen.getByRole('button', { name: 'Search' }))
  expect(screen.getByRole('alert').textContent).toMatch(/Remove identification/)
  expect(api.mock.calls.some(([path]) => path === '/search')).toBe(false)
  fireEvent.change(input, { target: { value: 'I am a farmer' } })
  fireEvent.click(screen.getByRole('button', { name: 'Search' }))
  expect(await screen.findByRole('heading', { name: 'Confirm details from your search' })).toBeTruthy()
  expect(api).toHaveBeenCalledWith('/search', { method: 'POST', body: { text: 'I am a farmer' } })
})

it('submits the specific source confirmation selected on a scheme page', async () => {
  boot('/schemes/pm-kisan')
  await screen.findByRole('heading', { name: 'PM-KISAN Samman Nidhi' })
  fireEvent.click(screen.getByText('What if I change an answer?'))
  fireEvent.change(screen.getByRole('combobox', { name: 'Meets the official land condition' }), {
    target: { value: 'true' },
  })
  fireEvent.click(screen.getByRole('button', { name: 'Check this scenario' }))
  await waitFor(() =>
    expect(api).toHaveBeenCalledWith('/recommendations', {
      method: 'POST',
      body: { scheme_id: 'pm-kisan', profile: { source_checks: { 'test-pm-kisan': true } } },
    }),
  )
  expect(await screen.findByText('2 people reported applying')).toBeTruthy()
})

it('opens the selected state directory and offers central schemes', async () => {
  boot('/states')
  fireEvent.click(await screen.findByRole('link', { name: 'Bihar' }))
  expect(await screen.findByRole('heading', { name: 'Bihar' })).toBeTruthy()
  expect(screen.getByRole('link', { name: 'See central schemes' }).getAttribute('href')).toContain(
    'state=Bihar',
  )
})
