/**
 * 进程与线程的概念对照 + 内存布局对比。
 *
 * 这个板块存在的理由：下面两个实验用了不同的建模单位——
 * 调度用进程、死锁用线程。不解释的话，看的人会以为是前后不一致。
 */

const ROWS: { label: string; process: string; thread: string }[] = [
  { label: '是什么', process: '资源分配单位', thread: 'CPU 调度单位' },
  { label: '地址空间', process: '各自独立', thread: '共享同一个' },
  { label: '创建开销', process: '大（要复制资源）', thread: '小' },
  { label: '通信方式', process: '需要 IPC', thread: '直接读写同一块内存' },
  { label: '谁在用', process: '下面的调度算法', thread: '下面的死锁演示' },
]

/** 一个进程盒子里的四段内存 */
function MemBlock({ name, dim = false }: { name: string; dim?: boolean }) {
  return (
    <div
      className={
        dim
          ? 'rounded-[2px] bg-canvas-subtle px-1.5 py-0.5 font-mono text-[9.5px] text-ink-3'
          : 'rounded-[2px] bg-surface px-1.5 py-0.5 font-mono text-[9.5px] text-ink-2'
      }
    >
      {name}
    </div>
  )
}

export function ProcessThreadCompare() {
  return (
    <div className="grid gap-5 lg:grid-cols-2">
      {/* 左：进程模型 */}
      <div className="rounded-md border border-line bg-surface p-5">
        <div className="flex items-baseline justify-between">
          <h3 className="text-h3 text-ink">进程模型</h3>
          <span className="font-mono text-[10.5px] text-ink-3">各自独立</span>
        </div>

        <div className="mt-4 flex items-end gap-4">
          {['进程 A', '进程 B'].map((name) => (
            <div key={name} className="flex-1 rounded-sm border border-line-strong p-2">
              <p className="mb-1 font-mono text-[10px] text-ink">{name}</p>
              <div className="space-y-1">
                <MemBlock name="代码" />
                <MemBlock name="数据" />
                <MemBlock name="堆" />
                <MemBlock name="栈" />
              </div>
            </div>
          ))}
        </div>

        <p className="mt-4 text-[11px] leading-relaxed text-ink-3">
          每个进程一整套地址空间。A 改了自己的变量，B 完全看不到——要交换数据只能走 IPC。
        </p>
      </div>

      {/* 右：线程模型 */}
      <div className="rounded-md border border-line bg-surface p-5">
        <div className="flex items-baseline justify-between">
          <h3 className="text-h3 text-ink">线程模型</h3>
          <span className="font-mono text-[10.5px] text-accent">共享地址空间</span>
        </div>

        <div className="mt-4 rounded-sm border border-accent/35 bg-accent-subtle/40 p-2">
          <p className="mb-1 font-mono text-[10px] text-ink">一个进程</p>

          <div className="rounded-[2px] border border-dashed border-accent/40 bg-surface px-1.5 py-1">
            <div className="flex flex-wrap gap-1">
              <MemBlock name="代码（共享）" dim />
              <MemBlock name="数据（共享）" dim />
              <MemBlock name="堆（共享）" dim />
            </div>
          </div>

          <div className="mt-1 flex gap-1">
            {['线程 1 栈', '线程 2 栈', '线程 3 栈'].map((name) => (
              <div
                key={name}
                className="flex-1 rounded-[2px] border border-accent/45 bg-accent-subtle px-1 py-0.5 text-center font-mono text-[9.5px] text-ink"
              >
                {name}
              </div>
            ))}
          </div>
        </div>

        <p className="mt-4 text-[11px] leading-relaxed text-ink-3">
          同一个进程里，代码、数据、堆都是共享的，只有栈各自一份。
          所以一个线程改的变量，另一个线程立刻看得见——这正是死锁产生的前提。
        </p>
      </div>

      {/* 对照表 */}
      <div className="overflow-hidden rounded-md border border-line bg-surface lg:col-span-2">
        <table className="w-full border-collapse text-left">
          <thead>
            <tr className="border-b border-line">
              <th className="w-[26%] px-4 py-2 font-mono text-[10.5px] font-normal text-ink-3" />
              <th className="px-4 py-2 font-mono text-[10.5px] font-normal text-ink">
                进程 Process
              </th>
              <th className="px-4 py-2 font-mono text-[10.5px] font-normal text-accent">
                线程 Thread
              </th>
            </tr>
          </thead>
          <tbody>
            {ROWS.map((row) => (
              <tr key={row.label} className="border-b border-line/60 last:border-0">
                <td className="px-4 py-2 text-[11.5px] text-ink-3">{row.label}</td>
                <td className="px-4 py-2 text-[11.5px] text-ink">{row.process}</td>
                <td className="px-4 py-2 text-[11.5px] text-ink">{row.thread}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* 为什么两边用了不同的模型 */}
      <div className="rounded-md border border-line bg-canvas-subtle px-5 py-4 lg:col-span-2">
        <p className="text-[12.5px] font-medium text-ink">
          为什么调度用进程，死锁却用线程？
        </p>
        <p className="mt-2 max-w-[62em] text-[11.5px] leading-relaxed text-ink-2">
          调度回答的是「CPU 时间分给谁」，教材原题（FCFS / SJF / 时间片轮转）排队的都是进程，
          沿用这个模型最贴近课堂。死锁回答的是「谁能先拿到共享资源」，
          而锁天然存在于共享地址空间里——用线程讲最自然，换成进程反而要先引入 IPC。
          两边不是前后矛盾，是<strong className="text-ink">两个问题各自最合适的模型</strong>。
        </p>
        <p className="mt-2 max-w-[62em] text-[11px] leading-relaxed text-ink-3">
          另外，本项目没有建模 I/O，所以调度里的进程状态只有「就绪 / 运行 / 终止」，
          没有教材五态里的「阻塞」。真实系统的阻塞主要来自 I/O 等待和锁等待。
        </p>
      </div>
    </div>
  )
}