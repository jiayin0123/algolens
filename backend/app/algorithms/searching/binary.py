"""二分查找——真实实现 + 步骤记录。

和前面五个排序算法不同的地方：
- 它不改动数组，只**收缩区间**；所以没有 swap / write，只有 focus + probe；
- 每次把区间砍一半，用 `trace.focus` 把新的区间画出来，直观看到"对半"；
- 命中时用完成色标出位置，没命中时区间会缩到空。

输入要求：数组必须升序排列（前端会自动整理，后端只做校验）。

签名没有写类型标注：`def binary_search(items, trace, target)` 比带标注的版本短 19 个字符，
带标注会顶到代码面板的折叠边界，把签名折成两行——在 Python 里那看起来像语法错误。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def binary_search(items, trace, target):
    lo = 0
    hi = len(items) - 1
    trace.init(f"查找 {target}", target=target)
    while lo <= hi:
        trace.focus(lo, hi, lo=lo, hi=hi)
        mid = (lo + hi) // 2
        trace.probe(mid, target, lo=lo, hi=hi, mid=mid)
        if items[mid] == target:
            trace.found(mid, target, lo=lo, hi=hi)
            return
        if items[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    trace.missed(target)
