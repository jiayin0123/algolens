import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

/**
 * 构建前置：重新生成中文字体子集。
 * 找不到 Python 或执行失败时不阻塞构建——沿用仓库里已生成的字体文件。
 */
const script = fileURLToPath(new URL('./subset-fonts.py', import.meta.url))
const candidates = [
  ['py', ['-3']],
  ['python3', []],
  ['python', []],
]

for (const [cmd, prefix] of candidates) {
  const result = spawnSync(cmd, [...prefix, script], { stdio: 'inherit' })

  if (result.error?.code === 'ENOENT') continue // 这个解释器不存在，试下一个

  // 解释器存在但脚本非零退出：告警但不阻断构建
  if (result.status !== 0) {
    console.warn('[fonts] 子集化未成功，沿用已生成的字体文件')
  }
  process.exit(0)
}

console.warn('[fonts] 未找到 Python 解释器，跳过字体子集化')
