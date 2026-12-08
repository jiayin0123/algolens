import { useCallback, useEffect, useState } from 'react'
import { ApiError, request } from '../../services/http'
import type {
  FunctionDetail,
  FunctionRunResponse,
  FunctionSummaryItem,
  FunctionTopic,
} from '../../types/function'

interface State<T> {
  data: T | null
  error: string | null
  loading: boolean
}

/** 主题列表（首页用） */
export function useFunctionTopics() {
  const [state, setState] = useState<State<FunctionTopic[]>>({
    data: null,
    error: null,
    loading: true,
  })

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    request<FunctionTopic[]>('/functions/topics', { signal: controller.signal })
      .then((data) => {
        if (!cancelled) setState({ data, error: null, loading: false })
      })
      .catch((error: unknown) => {
        if (cancelled) return
        if (error instanceof DOMException && error.name === 'AbortError') return
        setState({
          data: null,
          error: error instanceof ApiError ? error.message : '加载失败',
          loading: false,
        })
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [])

  return state
}

/** 详情 + 完整步骤序列（详情页用）。演示代码是固定的，所以一次取完。 */
export function useFunctionRun(slug: string) {
  // 用 key 记录"这份结果属于哪个 slug+第几次重试"，loading 由它推导
  const [settled, setSettled] = useState<{
    key: string
    data: FunctionRunResponse | null
    error: string | null
  }>({ key: '', data: null, error: null })
  const [attempt, setAttempt] = useState(0)

  const requestKey = `${slug}#${attempt}`

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    request<FunctionRunResponse>(`/functions/${slug}/run`, {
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
          error: error instanceof ApiError ? error.message : '执行失败，请重试',
        })
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [slug, requestKey])

  const retry = useCallback(() => setAttempt((value) => value + 1), [])

  const fresh = settled.key === requestKey
  return {
    data: settled.data,
    error: fresh ? settled.error : null,
    loading: !fresh,
    retry,
  }
}

/** 单个实验的元信息（标题、说明），用于页头 */
export function useFunctionDetail(slug: string) {
  const [detail, setDetail] = useState<FunctionDetail | null>(null)

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    request<FunctionDetail>(`/functions/${slug}`, { signal: controller.signal })
      .then((data) => {
        if (!cancelled) setDetail(data)
      })
      .catch(() => {
        /* 页头信息拿不到不影响主功能，静默降级 */
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [slug])

  return detail
}
/** 全部演示的元信息（首页按 topic 分组用） */
export function useFunctionSummaries() {
  const [data, setData] = useState<FunctionSummaryItem[] | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    request<FunctionSummaryItem[]>('/functions', { signal: controller.signal })
      .then(setData)
      .catch(() => {
        /* 列表失败时首页降级为只显示主题卡片 */
      })
    return () => controller.abort()
  }, [])

  return data
}