import { useEffect, useState } from 'react'
import { ApiError, request } from '../../services/http'
import type { DeadlockDemoSummary, DeadlockRunResponse } from '../../types/deadlock'

interface Settled<T> {
  key: string
  data: T | null
  error: string | null
}

export function useDeadlockDemos() {
  const [data, setData] = useState<DeadlockDemoSummary[] | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    request<DeadlockDemoSummary[]>('/deadlock', { signal: controller.signal })
      .then(setData)
      .catch(() => {
        /* 列表失败不影响主功能 */
      })
    return () => controller.abort()
  }, [])

  return data
}

export function useDeadlockRun(slug: string) {
  const [settled, setSettled] = useState<Settled<DeadlockRunResponse>>({
    key: '',
    data: null,
    error: null,
  })
  const [attempt, setAttempt] = useState(0)

  const requestKey = `${slug}#${attempt}`

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    request<DeadlockRunResponse>(`/deadlock/${slug}/run`, {
      method: 'POST',
      body: {},
      signal: controller.signal,
    })
      .then((data) => {
        if (!cancelled) setSettled({ key: requestKey, data, error: null })
      })
      .catch((error: unknown) => {
        if (cancelled) return
        if (error instanceof DOMException && error.name === 'AbortError') return
        setSettled({
          key: requestKey,
          data: null,
          error: error instanceof ApiError ? error.message : '加载失败，请重试',
        })
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [slug, requestKey])

  const fresh = settled.key === requestKey
  return {
    data: settled.data,
    error: fresh ? settled.error : null,
    loading: !fresh,
    retry: () => setAttempt((value) => value + 1),
  }
}