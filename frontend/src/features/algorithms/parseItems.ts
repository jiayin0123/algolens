const MIN_SIZE = 3
const MAX_SIZE = 12

export { MIN_SIZE, MAX_SIZE }

export interface ParseOk {
  values: number[]
}
export interface ParseError {
  error: string
}

/**
 * 容忍逗号 / 空格 / 中文逗号 / 分号 / 换行混合分隔。
 * 只接受 1–999 的正整数：柱状图没有负轴，这一条是可视化能力的边界，不是随意限制。
 */
export function parseItems(raw: string): ParseOk | ParseError {
  const parts = raw
    .trim()
    .split(/[\s,，;；]+/)
    .filter(Boolean)

  if (parts.length === 0) return { error: `请输入 ${MIN_SIZE}–${MAX_SIZE} 个正整数` }

  const values: number[] = []
  for (let index = 0; index < parts.length; index += 1) {
    const token = parts[index]
    if (!/^\d+$/.test(token)) {
      return { error: `第 ${index + 1} 个不是正整数：「${token}」` }
    }
    const value = Number(token)
    if (value < 1 || value > 999) {
      return { error: `第 ${index + 1} 个超出范围（1–999）：${value}` }
    }
    values.push(value)
  }

  if (values.length < MIN_SIZE) return { error: `至少 ${MIN_SIZE} 个数字，当前 ${values.length} 个` }
  if (values.length > MAX_SIZE) return { error: `最多 ${MAX_SIZE} 个数字，当前 ${values.length} 个` }
  return { values }
}