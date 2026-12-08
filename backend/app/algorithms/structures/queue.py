"""队列：用约瑟夫环来演示。

为什么选它：约瑟夫环是队列最漂亮的应用之一——
把队首的人挪到队尾（rotate），数到第 k 个就淘汰出队。
整个过程队首/队尾一直在动，FIFO 语义看得非常清楚。
"""

from __future__ import annotations

from app.algorithms.linear import QueueTracer


def josephus(items, trace: QueueTracer, n: int, k: int):
    trace.init(f"{n} 个人围成一圈，每数到第 {k} 个淘汰", n=n, k=k)

    for person in range(1, n + 1):
        trace.enqueue(person, f"第 {person} 个人入队")

    eliminated = []
    while len(trace) > 1:
        for _ in range(k - 1):
            person = trace.dequeue("还没数到第 k 个，先出队")
            trace.enqueue(person, f"{person} 挪到队尾重新排队")
        doomed = trace.peek("下一个正好是第 k 个")
        trace.dequeue(f"{doomed} 淘汰出队")
        eliminated.append(doomed)

    survivor = trace.items[0]
    order = " → ".join(str(x) for x in eliminated)
    trace.done(f"只剩 {survivor}，他就是最后留下的人（淘汰顺序：{order}）")