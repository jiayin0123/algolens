import { useEffect, useState } from 'react'
import { ApiError, request } from '../../services/http'

export interface BenchmarkPoint {
  n: number
  operations: number
  durationMs: number
}

export interface SortingBenchmark {
  slug: string
  label: string
  shape: string
  growth: string
  exponent: number
  points: BenchmarkPoint[]
}

export interface SearchPoint {
  n: number
  operations: number
  linearOperations: number
  durationMs: number
}

export interface SearchBenchmark {
  slug: string
  label: string
  growth: string
  exponent: number
  points: SearchPoint[]
}

interface State<T> {
  data: T | null
  error: string | null
  loading: boolean
}

/** 跑一次排序实验。参数变化会重新请求。 */
export function useSortingBenchmark(slug: string, sizes: number[], shape: string) {
  const key = `${slug}|${sizes.join(',')}|${shape}`
  const [state, setState] = useState<State<SortingBenchmark>>({
    data: null,
    error: null,
    loading: true,
  })

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    const query = new URLSearchParams({
      slug,
      sizes: sizes.join(','),
      shape,
    })

    request<SortingBenchmark>(`/benchmark/sorting?${query}`, { signal: controller.signal })
      .then((data) => {
        if (!cancelled) setState({ data, error: null, loading: false })
      })
      .catch((error: unknown) => {
        if (cancelled) return
        if (error instanceof DOMException && error.name === 'AbortError') return
        setState({
          data: null,
          // 把后端的真实原因透出来，不要吞成一句通用文案
          error: error instanceof ApiError ? error.message : '实验失败，请重试',
          loading: false,
        })
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [key, slug, shape, sizes])

  return state
}

/** 跑一次二分查找实验。 */
export function useSearchBenchmark(sizes: number[]) {
  const key = sizes.join(',')
  const [state, setState] = useState<State<SearchBenchmark>>({
    data: null,
    error: null,
    loading: true,
  })

  useEffect(() => {
    let cancelled = false
    const controller = new AbortController()

    request<SearchBenchmark>(`/benchmark/search?sizes=${key}`, { signal: controller.signal })
      .then((data) => {
        if (!cancelled) setState({ data, error: null, loading: false })
      })
      .catch((error: unknown) => {
        if (cancelled) return
        if (error instanceof DOMException && error.name === 'AbortError') return
        setState({
          data: null,
          // 把后端的真实原因透出来，不要吞成一句通用文案
          error: error instanceof ApiError ? error.message : '实验失败，请重试',
          loading: false,
        })
      })

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [key])

  return state
}