"""第二批算法的参数模型与文本解析。

为了不新增一堆输入面板，非数组/非图的算法统一用一个 text 字段，
由各自的解析函数把文本变成结构化参数。
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field, field_validator


def split_pair(text: str) -> tuple[str, str]:
    parts = [part.strip() for part in re.split(r"[|\n]", text) if part.strip()]
    if len(parts) != 2:
        raise ValueError("需要两段内容，用 | 分隔，例如 abcde|ace")
    return parts[0], parts[1]


def parse_single(text: str) -> str:
    value = text.strip()
    if not value:
        raise ValueError("内容不能为空")
    return value


def _int_list(text: str) -> list[int]:
    tokens = [token for token in re.split(r"[,，\s]+", text.strip()) if token]
    if not tokens:
        raise ValueError("列表不能为空")
    try:
        return [int(token) for token in tokens]
    except ValueError as exc:
        raise ValueError("列表里只能填整数") from exc


def parse_knapsack(text: str) -> tuple[list[int], list[int], int]:
    parts = [part.strip() for part in text.split("|")]
    if len(parts) != 3:
        raise ValueError("格式：重量列表 | 价值列表 | 容量，例如 2,3,4 | 3,4,5 | 5")
    weights = _int_list(parts[0])
    values = _int_list(parts[1])
    if len(weights) != len(values):
        raise ValueError("重量和价值数量必须相同")
    if not weights or len(weights) > 8:
        raise ValueError("物品数量需要在 1 到 8 之间")
    if any(weight <= 0 or weight > 99 for weight in weights):
        raise ValueError("重量需要在 1 到 99 之间")
    if any(value <= 0 or value > 99 for value in values):
        raise ValueError("价值需要在 1 到 99 之间")
    try:
        capacity = int(parts[2])
    except ValueError as exc:
        raise ValueError("容量必须是整数") from exc
    if capacity < 1 or capacity > 10:
        raise ValueError("容量需要在 1 到 10 之间（为了看得清）")
    return weights, values, capacity


def parse_combination(text: str) -> tuple[list[int], int]:
    parts = [part.strip() for part in text.split("|")]
    if len(parts) != 2:
        raise ValueError("格式：候选列表 | 目标和，例如 2,3,6,7 | 7")
    items = _int_list(parts[0])
    if not items or len(items) > 8:
        raise ValueError("候选数量需要在 1 到 8 之间")
    if any(item <= 0 or item > 99 for item in items):
        raise ValueError("候选数需要在 1 到 99 之间")
    try:
        target = int(parts[1])
    except ValueError as exc:
        raise ValueError("目标和必须是整数") from exc
    if target < 1 or target > 30:
        raise ValueError("目标和需要在 1 到 30 之间")
    return items, target


def parse_n(text: str) -> int:
    try:
        value = int(text.strip())
    except ValueError as exc:
        raise ValueError("请输入一个整数 n") from exc
    if value < 4 or value > 8:
        raise ValueError("N 皇后只演示 4 到 8 皇后")
    return value


def parse_intervals(text: str) -> list[tuple[int, int]]:
    tokens = [token for token in re.split(r"[,，;；\s]+", text.strip()) if token]
    if not tokens:
        raise ValueError("至少输入一个区间")
    if len(tokens) > 12:
        raise ValueError("最多输入 12 个区间")
    intervals: list[tuple[int, int]] = []
    for token in tokens:
        matched = re.fullmatch(r"(\d+)\s*-\s*(\d+)", token)
        if not matched:
            raise ValueError("区间格式应为 开始-结束，例如 1-4")
        start, end = int(matched.group(1)), int(matched.group(2))
        if start < 0 or end > 99 or start >= end:
            raise ValueError("区间需要满足 0 ≤ 开始 < 结束 ≤ 99")
        intervals.append((start, end))
    return intervals


def parse_words(text: str) -> list[str]:
    words = [word.strip() for word in re.split(r"[,，\s]+", text.strip()) if word.strip()]
    if not words:
        raise ValueError("至少输入一个单词")
    if len(words) > 10:
        raise ValueError("最多输入 10 个单词")
    for word in words:
        if len(word) > 12:
            raise ValueError("单个单词最多 12 个字符")
        if not word.isalnum():
            raise ValueError("单词只能包含字母或数字")
    return words


def parse_unions(text: str) -> list[tuple[int, int]]:
    tokens = [token for token in re.split(r"[,，;；\s]+", text.strip()) if token]
    if not tokens:
        raise ValueError("至少输入一次合并操作")
    if len(tokens) > 12:
        raise ValueError("最多输入 12 次合并操作")
    pairs: list[tuple[int, int]] = []
    for token in tokens:
        matched = re.fullmatch(r"(\d+)\s*-\s*(\d+)", token)
        if not matched:
            raise ValueError("合并操作格式应为 1-2, 2-3")
        left, right = int(matched.group(1)), int(matched.group(2))
        if left < 1 or right < 1 or left > 20 or right > 20:
            raise ValueError("元素编号需要在 1 到 20 之间")
        if left == right:
            raise ValueError("合并的两个元素不能相同")
        pairs.append((left, right))
    return pairs


def parse_int_list(text: str) -> list[int]:
    values = _int_list(text)
    if len(values) > 20:
        raise ValueError("最多输入 20 个整数")
    return values


def parse_array_window(text: str) -> tuple[list[int], int]:
    parts = [part.strip() for part in text.split("|")]
    if len(parts) != 2:
        raise ValueError("格式：数组 | 窗口大小，例如 1,3,-1,-3,5,3,6,7|3")
    values = parse_int_list(parts[0])
    if not values:
        raise ValueError("数组不能为空")
    try:
        window = int(parts[1])
    except ValueError as exc:
        raise ValueError("窗口大小必须是整数") from exc
    if window < 1 or window > len(values):
        raise ValueError("窗口大小需要在 1 到数组长度之间")
    return values, window


def parse_coin_change(text: str) -> tuple[list[int], int]:
    parts = [part.strip() for part in text.split("|")]
    if len(parts) != 2:
        raise ValueError("格式：硬币面额 | 目标金额，例如 1,2,5|11")
    coins = _int_list(parts[0])
    if not coins or len(coins) > 8:
        raise ValueError("硬币种类需要在 1 到 8 之间")
    if any(coin <= 0 or coin > 99 for coin in coins):
        raise ValueError("硬币面额需要在 1 到 99 之间")
    try:
        amount = int(parts[1])
    except ValueError as exc:
        raise ValueError("目标金额必须是整数") from exc
    if amount < 1 or amount > 30:
        raise ValueError("目标金额需要在 1 到 30 之间")
    return coins, amount


def parse_two_ints(text: str) -> tuple[int, int]:
    tokens = [token for token in re.split(r"[,，\s]+", text.strip()) if token]
    if len(tokens) != 2:
        raise ValueError("需要两个整数，例如 3,7")
    try:
        first, second = int(tokens[0]), int(tokens[1])
    except ValueError as exc:
        raise ValueError("两个参数都必须是整数") from exc
    if first < 1 or second < 1 or first > 8 or second > 8:
        raise ValueError("网格尺寸需要在 1 到 8 之间")
    return first, second


def parse_grid(text: str) -> list[list[str]]:
    rows = [row.strip() for row in re.split(r"[|\n;；]", text.strip()) if row.strip()]
    if not rows:
        raise ValueError("至少输入一行网格")
    if len(rows) > 8:
        raise ValueError("最多 8 行")
    width = len(rows[0])
    if width == 0 or width > 8:
        raise ValueError("每行长度需要在 1 到 8 之间")
    for row in rows:
        if len(row) != width or any(char not in "01" for char in row):
            raise ValueError("每一行必须等长，且只能包含 0 和 1")
    return [list(row) for row in rows]


def parse_lru(text: str) -> tuple[int, list[int]]:
    parts = [part.strip() for part in text.split("|")]
    if len(parts) != 2:
        raise ValueError("格式：容量 | 访问序列，例如 2|1,2,1,3,2,4")
    try:
        capacity = int(parts[0])
    except ValueError as exc:
        raise ValueError("容量必须是整数") from exc
    if capacity < 1 or capacity > 5:
        raise ValueError("容量需要在 1 到 5 之间")
    accesses = parse_int_list(parts[1])
    if not accesses:
        raise ValueError("访问序列不能为空")
    return capacity, accesses


def parse_stair_n(text: str) -> int:
    try:
        value = int(text.strip())
    except ValueError as exc:
        raise ValueError("请输入一个整数 n") from exc
    if value < 2 or value > 20:
        raise ValueError("爬楼梯演示 2 到 20 级")
    return value


def parse_parentheses_n(text: str) -> int:
    try:
        value = int(text.strip())
    except ValueError as exc:
        raise ValueError("请输入一个整数 n") from exc
    if value < 1 or value > 5:
        raise ValueError("括号生成演示 1 到 5 对括号")
    return value


class TextParams(BaseModel):
    text: str = Field(min_length=1, max_length=200, description="文本形式的参数")

    @field_validator("text")
    @classmethod
    def check_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("输入不能为空")
        return value


class PairParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_pair(cls, value: str) -> str:
        split_pair(value)
        return value


class StringParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_single(cls, value: str) -> str:
        parse_single(value)
        return value


class KnapsackParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_knapsack(cls, value: str) -> str:
        parse_knapsack(value)
        return value


class CombinationSumParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_combination(cls, value: str) -> str:
        parse_combination(value)
        return value


class NQueensParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_n(cls, value: str) -> str:
        parse_n(value)
        return value


class ActivityParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_intervals(cls, value: str) -> str:
        parse_intervals(value)
        return value


class TrieParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_words(cls, value: str) -> str:
        parse_words(value)
        return value


class UnionFindParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_unions(cls, value: str) -> str:
        parse_unions(value)
        return value


class IntListParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_list(cls, value: str) -> str:
        parse_int_list(value)
        return value


class ArrayWindowParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_window(cls, value: str) -> str:
        parse_array_window(value)
        return value


class CoinChangeParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_coin_change(cls, value: str) -> str:
        parse_coin_change(value)
        return value


class TwoIntsParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_ints(cls, value: str) -> str:
        parse_two_ints(value)
        return value


class GridParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_grid(cls, value: str) -> str:
        parse_grid(value)
        return value


class LruParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_lru(cls, value: str) -> str:
        parse_lru(value)
        return value


class StairParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_stairs(cls, value: str) -> str:
        parse_stair_n(value)
        return value


class ParenthesesParams(TextParams):
    @field_validator("text")
    @classmethod
    def check_parentheses(cls, value: str) -> str:
        parse_parentheses_n(value)
        return value
