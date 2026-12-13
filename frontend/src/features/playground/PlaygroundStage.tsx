import type { PlaygroundStep, PlaygroundView } from '../../types/playground'
import type { Cell, Step } from '../../types/step'
import { FrameStack } from '../functions/CallStackStage'
import { Visualizer } from '../visualization/Visualizer'

/** 把选中视图包装成 Visualizer 认识的 Step。
 *
 * 只借用 state / highlights / variables 三个字段，
 * event_type 用 'line'（"执行了一行"），没有更强的语义要表达。 */
function asStep(step: PlaygroundStep, view: PlaygroundView, withHighlights: boolean): Step {
  // 变量面板里的值都是字符串，这里只把"看着像整数"的挑出来，
  // 让数组舞台能显示 i / j 指针（和算法页同一个能力）
  const variables: Record<string, Cell | null> = {}
  const top = step.frames[step.frames.length - 1]
  for (const [name, text] of Object.entries(top?.locals ?? {})) {
    if (/^-?\d+$/.test(text) && text.length <= 6) variables[name] = Number(text)
  }

  return {
    step: step.step,
    event_type: step.event === 'done' ? 'done' : 'line',
    code_line: step.code_line,
    description: step.description,
    state: view.state,
    // 被用户"提升"上来的卫星没有这一步的语义高亮（那是给后端主舞台算的）
    highlights: withHighlights ? step.highlights : [],
    variables,
  }
}

const FRAME_EVENT = {
  call: 'call',
  line: 'line',
  return: 'return',
  done: 'done',
  error: 'done',
} as const

/**
 * 自定义代码区的舞台。
 *
 * 有可画的数据结构就交给 Visualizer（和算法页共用渲染器）；
 * 没有（比如只写了一句 print）就退回调用栈——
 * 空白舞台会让人以为程序没跑，而调用栈至少说明了"执行到哪了"。
 */
export function PlaygroundStage({
  step,
  view,
  isPrimary,
}: {
  step: PlaygroundStep
  view: PlaygroundView | null
  /** 当前主舞台是不是后端给的那个（用户点卫星卡换过就不是） */
  isPrimary: boolean
}) {
  if (view) {
    return (
      <div data-playground-stage={view.state.kind} data-stage-name={view.name}>
        <Visualizer
          step={asStep(step, view, isPrimary)}
          treeTitle="树"
          treeHint="按对象属性推断"
          // 算法页的图会铺满约 1000px 的舞台；这里左栏只有 ~850px，
          // 用同样的尺寸画出来边会拉得很长，节点还会顶到卡片边上
          graphMaxWidth={600}
          graphMaxHeight={360}
        />
      </div>
    )
  }

  return (
    <div data-playground-stage="frames" className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">调用栈</span>
          <span className="tabular font-mono text-data text-ink-3">深度 {step.frames.length}</span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          没有可画的数据
        </span>
      </div>

      <div className="min-h-[280px] px-4 py-3.5">
        <FrameStack
          frames={step.frames}
          event={FRAME_EVENT[step.event]}
          changed={step.changed}
          emptyText="脚本已结束"
        />
      </div>

      <p className="border-t border-line px-5 py-2.5 text-[11.5px] text-ink-3">
        这段代码还没有值得画的结构。给它一个列表、字典、集合或节点对象，舞台就会自动切过去。
      </p>
    </div>
  )
}
