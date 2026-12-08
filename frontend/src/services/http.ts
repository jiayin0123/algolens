import type { RunResult } from '../types/step'

const API_BASE = import.meta.env.VITE_API_BASE ?? '/api/v1'

export class ApiError extends Error {
  readonly code: string
  readonly field: string | null

  constructor(code: string, message: string, field: string | null = null) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.field = field
  }
}

function anySignal(signals: AbortSignal[]): AbortSignal {
  const controller = new AbortController()
  for (const signal of signals) {
    if (signal.aborted) {
      controller.abort()
      break
    }
    signal.addEventListener('abort', () => controller.abort(), { once: true })
  }
  return controller.signal
}

interface RequestOptions {
  method?: 'GET' | 'POST'
  body?: unknown
  signal?: AbortSignal
  timeoutMs?: number
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body, signal, timeoutMs = 8000 } = options

  const timeout = new AbortController()
  const timer = window.setTimeout(() => timeout.abort(), timeoutMs)
  const combined = signal ? anySignal([signal, timeout.signal]) : timeout.signal

  try {
    const response = await fetch(`${API_BASE}${path}`, {
      method,
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: combined,
    })

    if (!response.ok) {
      // 后端所有错误都是 {"error": {code, message, field, hint}}，只解析这一种形状
      const payload = (await response.json().catch(() => null)) as
        | { error?: { code?: string; message?: string; field?: string | null } }
        | null
      const detail = payload?.error
      throw new ApiError(
        detail?.code ?? 'HTTP_ERROR',
        detail?.message ?? `请求失败（HTTP ${response.status}）`,
        detail?.field ?? null,
      )
    }

    return (await response.json()) as T
  } catch (error) {
    if (error instanceof ApiError) throw error

    if (error instanceof DOMException && error.name === 'AbortError') {
      // 外部取消（切换输入/离开页面）不当作错误；只有内部超时才算
      if (timeout.signal.aborted) throw new ApiError('TIMEOUT', '请求超时，后端没有在 8 秒内返回')
      throw error
    }

    throw new ApiError('NETWORK_ERROR', '连不上后端服务，确认它已经启动')
  } finally {
    window.clearTimeout(timer)
  }
}

export function runAlgorithm(
  slug: string,
  params: Record<string, unknown>,
  signal?: AbortSignal,
): Promise<RunResult> {
  return request<RunResult>(`/algorithms/${slug}/run`, {
    method: 'POST',
    body: { params, options: { max_steps: 2000 } },
    signal,
  })
}
