/* @vitest-environment node */
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'
import { expect, it, vi } from 'vitest'

const source = readFileSync(new URL('../public/sw.js', import.meta.url), 'utf8')
const origin = 'http://localhost:5187'

function worker() {
  const handlers = new Map()
  const root = new Response('<script src="/assets/index.js"></script>')
  const cache = {
    put: vi.fn(),
    match: vi.fn(async (key) => (key === '/' ? root.clone() : undefined)),
    addAll: vi.fn(),
  }
  const network = vi.fn()
  runInNewContext(source, {
    self: {
      location: { origin },
      addEventListener: (name, callback) => handlers.set(name, callback),
      skipWaiting: vi.fn(),
    },
    caches: { open: async () => cache },
    fetch: network,
    URL,
    Response,
  })
  function request(path, options = {}) {
    const respondWith = vi.fn()
    const method = options.method ?? 'GET'
    const mode = options.mode ?? 'cors'
    handlers.get('fetch')({
      request: {
        url: new URL(path, origin).href,
        method,
        mode,
        headers: new Headers(options.headers),
      },
      respondWith,
    })
    return respondWith.mock.calls[0]?.[0]
  }
  return { handlers, network, cache, request }
}

it('preloads the built application assets and serves the shell offline', async () => {
  const { handlers, cache, network, request } = worker()
  const finished = vi.fn()
  handlers.get('install')({ waitUntil: finished })
  await finished.mock.calls[0][0]
  expect(cache.addAll).toHaveBeenCalledWith(['/assets/index.js'])

  network.mockRejectedValueOnce(new Error('Offline'))
  expect(await (await request('/states/bihar', { mode: 'navigate' })).text()).toContain('index.js')
})

it('caches the public catalog and leaves account and search requests outside the cache', async () => {
  const { cache, network, request } = worker()
  network.mockResolvedValueOnce(new Response('[{"id":"pm-kisan"}]'))
  await request('/api/schemes')
  expect(cache.put).toHaveBeenCalledTimes(1)
  expect(request('/api/account/export', { headers: { Authorization: 'Bearer dummy' } })).toBeUndefined()
  expect(request('/api/search', { method: 'POST' })).toBeUndefined()
  expect(request('/api/schemes?q=farmer')).toBeUndefined()
  expect(network).toHaveBeenCalledTimes(1)
})
