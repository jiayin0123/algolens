import type { Step } from '../../types/step'
import { ArrayStage } from './ArrayStage'
import { GraphStage } from './GraphStage'
import { LinkedListStage } from './LinkedListStage'
import { QueueStage } from './QueueStage'
import { StackStage } from './StackStage'
import { TreeStage } from './TreeStage'

/**
 * 可视化登记表：按 state.kind 分发到对应渲染器。
 *
 * 这是"可视化层与算法解耦"的落点——新增一种数据结构形态时，
 * 只需要在这里注册一个渲染器，页面本身不用改。
 */
export function Visualizer({ step, kinds }: { step: Step; kinds?: string[] }) {
  switch (step.state.kind) {
    case 'array':
      return <ArrayStage step={step} kinds={kinds} />
    case 'stack':
      return <StackStage step={step} kinds={kinds} />
    case 'queue':
      return <QueueStage step={step} kinds={kinds} />
    case 'linked-list':
      return <LinkedListStage step={step} kinds={kinds} />
    case 'tree':
      return <TreeStage step={step} kinds={kinds} />
    case 'graph':
      return <GraphStage step={step} kinds={kinds} />
    default: {
      // 后端先发了前端还不认识的形态时，降级展示而不是白屏
      const unknown = step.state as { kind?: string }
      return (
        <div className="flex min-h-[240px] flex-col items-center justify-center gap-2 rounded-lg border border-dashed border-line bg-surface px-6 text-center">
          <p className="text-body-sm text-ink-2">暂不支持的可视化形态</p>
          <p className="font-mono text-[11px] text-ink-3">kind = {unknown.kind ?? '未知'}</p>
        </div>
      )
    }
  }
}