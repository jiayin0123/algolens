import { useCallback, useEffect, useState } from 'react'
import { ApiError, request } from '../../services/http'
import type {
  CompareResponse,
  ProcessSpec,
  ScheduleRunResponse,
  SchedulingAlgorithm,
} from '../../types/scheduling'

interface Settled<T> {
  key: string
  data: T | null
  error: string | null
}

function usePost<T>(path: string, body: unknown, enabled = true) {
  const key = enabled ? JSON.stringify(body) : ''
  const [settled, setSettled] = useState<Settled<T>>({ key: '', data: null, error: null })
  const [attempt, setAttempt] = useState(0)

  const requestKey = `${key}#${attempt}`

  useEffect(() => {
    if (!enabled) return
    let cancelled = false
    const controller = new AbortController()

    request<T>(path, { method: 'POST', body, signal: controller.signal })
      .then((data) => {
        if (!cancelled) setSettled({ key: requestKey, data, error: null })
      })
      .catch((error: unknown) => {
        if (cancelled) return
        if (error instanceof DOMException && error.name === 'AbortError') return
        setSettled({
          key: requestKey,
          data: null,
          error: error instanceof ApiError ? error.message : '执行失败，请重试',
        })
      })

    return () => {
      cancelled = true
      controller.abort()
    }
    // body 已经序列化进 key，不需要再进依赖
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, requestKey, enabled])

  const retry = useCallback(() => setAttempt((value) => value + 1), [])
  const fresh = settled.key === requestKey

  return {
    data: settled.data,
    error: fresh ? settled.error : null,
    loading: enabled && !fresh,
    retry,
  }
}

export function useSchedulingAlgorithms() {
  const [data, setData] = useState<SchedulingAlgorithm[] | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    request<SchedulingAlgorithm[]>('/scheduling/algorithms', { signal: controller.signal })
      .then(setData)
      .catch(() => {
        /* 列表拿不到不影响主功能 */
      })
    return () => controller.abort()
  }, [])

  return data
}

/** 跑单个算法 */
export function useScheduleRun(slug: string, processes: ProcessSpec[], quantum: number) {
  return usePost<ScheduleRunResponse>(
    `/scheduling/${slug}/run`,
    { processes, quantum },
    processes.length > 0,
  )
}

/** 同一组进程跑全部算法 */
export function useScheduleCompare(processes: ProcessSpec[], quantum: number, enabled: boolean) {
  return usePost<CompareResponse>('/scheduling/compare', { processes, quantum }, enabled)
}