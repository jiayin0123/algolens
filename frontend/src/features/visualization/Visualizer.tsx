import type { Step } from '../../types/step'
import { ArrayStage } from './ArrayStage'
import { GraphStage } from './GraphStage'
import { LinkedListStage } from './LinkedListStage'
import { MatrixStage } from './MatrixStage'
import { QueueStage } from './QueueStage'
import { SetStage } from './SetStage'
import { StackStage } from './StackStage'
import { TextStage } from './TextStage'
import { TreeStage } from './TreeStage'

interface VisualizerProps {
  step: Step
  kinds?: string[]
  /** 覆盖树阶段的标题：自定义代码区画的是"用户的对象"，不是 BST 或堆 */
  treeTitle?: string
  treeHint?: string
  /** 图阶段的显示上限。默认值服务算法页；自定义代码区的舞台更窄，传小一点 */
  graphMaxWidth?: number
  graphMaxHeight?: number
  /** 矩阵阶段标题（DP 表 / 字符串表 / 哈希桶等） */
  matrixTitle?: string
  matrixHint?: string
}

/**
 * 可视化登记表：按 state.kind 分发到对应渲染器。
 *
 * 这是"可视化层与算法解耦"的落点——新增一种数据结构形态时，
 * 只需要在这里注册一个渲染器，页面本身不用改。
 */
export function Visualizer({
  step,
  kinds,
  treeTitle,
  treeHint,
  graphMaxWidth,
  graphMaxHeight,
  matrixTitle,
  matrixHint,
}: VisualizerProps) {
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
      return <TreeStage step={step} kinds={kinds} title={treeTitle} hint={treeHint} />
    case 'graph':
      return <GraphStage step={step} kinds={kinds} maxWidth={graphMaxWidth} maxHeight={graphMaxHeight} />
    case 'matrix':
      return <MatrixStage step={step} title={matrixTitle} hint={matrixHint} />
    case 'set':
      return <SetStage step={step} />
    case 'text':
      return <TextStage step={step} />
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
