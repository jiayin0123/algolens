import { BINARY_CONTENT } from './binarySearch'
import { BUBBLE_CONTENT } from './bubbleSort'
import { INSERTION_CONTENT } from './insertionSort'
import { MERGE_CONTENT } from './mergeSort'
import { BST_CONTENT } from './bst'
import { BFS_CONTENT, DFS_CONTENT, DIJKSTRA_CONTENT } from './graph'
import { HEAP_CONTENT } from './heap'
import { LINKED_LIST_CONTENT } from './linkedList'
import { QUEUE_CONTENT } from './queue'
import { RED_BLACK_TREE_CONTENT } from './redBlackTree'
import { KRUSKAL_CONTENT, PRIM_CONTENT } from './mst'
import {
  BELLMAN_FORD_CONTENT,
  COUNTING_SORT_CONTENT,
  HEAP_SORT_CONTENT,
  LINEAR_SEARCH_CONTENT,
  SHELL_SORT_CONTENT,
  TOPOLOGICAL_SORT_CONTENT,
} from './extended'
import { QUICK_CONTENT } from './quickSort'
import { SELECTION_CONTENT } from './selectionSort'
import { STACK_CONTENT } from './stack'
import type { AlgorithmContent } from './types'

export type { AlgorithmContent, Complexity, ComplexityCurve } from './types'

/**
 * 教学文案只在前端存一份。
 * 算法实现与步骤由后端提供——两者通过 slug 对齐，不共享文件。
 */
export const CONTENT: Record<string, AlgorithmContent> = {
  'bubble-sort': BUBBLE_CONTENT,
  'selection-sort': SELECTION_CONTENT,
  'insertion-sort': INSERTION_CONTENT,
  'quick-sort': QUICK_CONTENT,
  'merge-sort': MERGE_CONTENT,
  'binary-search': BINARY_CONTENT,
  stack: STACK_CONTENT,
  queue: QUEUE_CONTENT,
  'linked-list': LINKED_LIST_CONTENT,
  bst: BST_CONTENT,
  'red-black-tree': RED_BLACK_TREE_CONTENT,
  heap: HEAP_CONTENT,
  bfs: BFS_CONTENT,
  dfs: DFS_CONTENT,
  dijkstra: DIJKSTRA_CONTENT,
  prim: PRIM_CONTENT,
  kruskal: KRUSKAL_CONTENT,
  'heap-sort': HEAP_SORT_CONTENT,
  'shell-sort': SHELL_SORT_CONTENT,
  'counting-sort': COUNTING_SORT_CONTENT,
  'linear-search': LINEAR_SEARCH_CONTENT,
  'topological-sort': TOPOLOGICAL_SORT_CONTENT,
  'bellman-ford': BELLMAN_FORD_CONTENT,
}

export const getContent = (slug: string) => CONTENT[slug]
