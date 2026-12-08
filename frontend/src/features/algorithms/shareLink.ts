import { useCallback, useState } from 'react'

/** 把数组编码成 URL 参数，例如 [5,3,1] → "5-3-1"（逗号在 query 里太吵） */
export function encodeItems(items: number[]): string {
  return items.join('-')
}

/** 解析 URL 里的数组参数；不合法就返回 null，由调用方回落到默认值 */
export function decodeItems(raw: string | null): number[] | null {
  if (!raw) return null
  const values = raw
    .split('-')
    .map((token) => Number(token))
    .filter((value) => Number.isInteger(value) && value >= 1 && value <= 999)
  // 长度必须和原 token 数一致，否则说明有非法片段
  if (values.length !== raw.split('-').length) return null
  if (values.length < 2 || values.length > 48) return null
  return values
}

export function decodeTarget(raw: string | null): number | null {
  if (!raw) return null
  const value = Number(raw)
  return Number.isInteger(value) && value >= 1 && value <= 999 ? value : null
}

/** 步骤号：0 起（对应游标），URL 里只在非首帧时出现 */
export function decodeStep(raw: string | null): number {
  if (!raw) return 0
  const value = Number(raw)
  return Number.isInteger(value) && value > 0 && value < 5000 ? value : 0
}

type CopyState = 'idle' | 'copied' | 'failed'

/**
 * 复制当前页面的完整链接。
 * 剪贴板 API 在非安全上下文（http + 非 localhost）下不可用，所以要给失败态，
 * 而不是静默失败——用户点了一下没反应是最糟的反馈。
 */
export function useCopyLink() {
  const [state, setState] = useState<CopyState>('idle')

  const copy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(window.location.href)
      setState('copied')
    } catch {
      setState('failed')
    }
    window.setTimeout(() => setState('idle'), 1800)
  }, [])

  return { state, copy }
}