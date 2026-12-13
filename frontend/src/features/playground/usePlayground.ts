import { useCallback, useRef, useState } from 'react'
import { ApiError, request } from '../../services/http'
import type { PlaygroundResponse } from '../../types/playground'

interface Settled {
  data: PlaygroundResponse | null
  error: string | null
}

/**
 * 执行用户代码。
 *
 * 和 useRun 的区别：这里是"点一下跑一次"，不是"输入变了就重跑"。
 * 所以没有 key 推导，改成显式调用 run()。
 */
export function usePlayground() {
  const [settled, setSettled] = useState<Settled>({ data: null, error: null })
  const [loading, setLoading] = useState(false)
  const inflight = useRef<AbortController | null>(null)

  const run = useCallback(async (code: string, options?: { max_steps?: number }) => {
    inflight.current?.abort()
    const controller = new AbortController()
    inflight.current = controller

    setLoading(true)
    setSettled((prev) => ({ data: prev.data, error: null }))
    try {
      const data = await request<PlaygroundResponse>('/playground/run', {
        method: 'POST',
        body: { code, options: { max_steps: options?.max_steps ?? 400, timeout_ms: 4000 } },
        signal: controller.signal,
        // 子进程有 4s 预算 + 启动开销，比默认的 8s 宽一点
        timeoutMs: 12000,
      })
      setSettled({ data, error: null })
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') return
      const message = error instanceof ApiError ? error.message : '执行失败，请重试'
      setSettled((prev) => ({ data: prev.data, error: message }))
    } finally {
      if (inflight.current === controller) {
        inflight.current = null
        setLoading(false)
      }
    }
  }, [])

  const clear = useCallback(() => setSettled({ data: null, error: null }), [])

  // 失败时**保留**上一次的结果（而不是清空），但调用方必须能知道
  // "屏幕上这份是旧的"——否则用户会看到"改了代码，图没变"
  return { data: settled.data, error: settled.error, loading, run, clear }
}
