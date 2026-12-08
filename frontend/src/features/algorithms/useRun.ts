import { useCallback, useEffect, useState } from 'react'
import { ApiError, runAlgorithm } from '../../services/http'
import type { RunResult } from '../../types/step'

interface Settled {
  /** 这份结果对应的请求键；与当前键不同就说明还在加载 */
  key: string
  data: RunResult | null
  error: string | null
}

/**
 * 把「当前输入」换成「一帧序列」。
 *
 * loading 不单独存状态，而是"已有结果的 key 是否等于当前 key"推导出来的：
 * 这样切换输入时不需要在 effect 里 setState 制造一次额外渲染。
 */
export function useRun(slug: string, params: Record<string, unknown>) {
  const key = JSON.stringify(params)
  const requestKey = `${slug}::${key}`

  const [settled, setSettled] = useState<Settled>({ key: '', data: null, error: null })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    // 用 key 反解参数，避免闭包里捕获一个每次渲染都新建的对象
    const parsed = JSON.parse(key) as Record<string, unknown>

    runAlgorithm(slug, parsed, controller.signal)
      .then((data) => {
        if (cancelled) return
        setSettled({ key: requestKey, data, error: null })
      })
      .catch((error: unknown) => {
        if (cancelled) return
        if (error instanceof DOMException && error.name === 'AbortError') return
        const message = error instanceof ApiError ? error.message : '执行失败，请重试'
        setSettled((prev) => ({ key: requestKey, data: prev.data, error: message }))
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [requestKey, slug, key, attempt])

  const retry = useCallback(() => setAttempt((value) => value + 1), [])

  const loading = settled.key !== requestKey
  const fresh = settled.key === requestKey

  return {
    data: settled.data,
    error: fresh ? settled.error : null,
    loading,
    retry,
  }
}