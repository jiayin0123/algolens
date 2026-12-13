"""限流。

这个接口是"公网可执行任意代码"的入口，不设闸门的话：
- 一个人连点 50 次，就把线程池和 CPU 全占了；
- 免费实例只有 0.1 核，两次并发就够卡住整站。

只做两件事，够用就好：
1. 同时最多 2 个执行（信号量，拿不到立刻失败，不排队）；
2. 同一 IP 每分钟最多 20 次。

内存里计数，重启即清零——对课程项目来说，这比引入 Redis 合理。
"""

from __future__ import annotations

import os
import threading
import time

WINDOW_SECONDS = 60.0
# 默认 60 次/分：够一个人反复改代码试运行，又不至于让一台机器刷爆单实例。
# 部署时可以用 ALGOLENS_PLAYGROUND_RPM 调低。
MAX_PER_WINDOW = max(5, int(os.getenv("ALGOLENS_PLAYGROUND_RPM", "60")))
MAX_CONCURRENT = 2

_slots = threading.BoundedSemaphore(MAX_CONCURRENT)
_lock = threading.Lock()
_hits: dict[str, list[float]] = {}


class Busy(Exception):
    """执行槽位已满。"""


class RateLimited(Exception):
    """这个 IP 请求太频繁。"""

    def __init__(self, retry_after: int) -> None:
        super().__init__("请求太频繁")
        self.retry_after = retry_after


def _prune(now: float) -> None:
    for key, stamps in list(_hits.items()):
        fresh = [stamp for stamp in stamps if now - stamp < WINDOW_SECONDS]
        if fresh:
            _hits[key] = fresh
        else:
            _hits.pop(key, None)


def acquire(client: str) -> None:
    """先记一次请求，再抢执行槽。顺序反过来会让被限流的请求也占着槽。"""
    now = time.monotonic()
    with _lock:
        recent = [stamp for stamp in _hits.get(client, []) if now - stamp < WINDOW_SECONDS]
        if len(recent) >= MAX_PER_WINDOW:
            _hits[client] = recent
            retry_after = max(1, int(WINDOW_SECONDS - (now - recent[0])))
            raise RateLimited(retry_after)
        recent.append(now)
        _hits[client] = recent
        if len(_hits) > 256:  # 防止键无限增长
            _prune(now)

    if not _slots.acquire(blocking=False):
        raise Busy()


def release() -> None:
    try:
        _slots.release()
    except ValueError:
        # 多释放一次不是致命错误，忽略
        pass


def snapshot() -> dict[str, int]:
    """测试里用来确认槽位没有泄漏。"""
    with _lock:
        return {"clients": len(_hits), "free_slots": _slots._value}  # noqa: SLF001
