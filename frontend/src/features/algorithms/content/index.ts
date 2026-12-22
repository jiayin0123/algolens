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
import {
  ACTIVITY_SELECTION_CONTENT,
  AVL_CONTENT,
  A_STAR_CONTENT,
  COMBINATION_SUM_CONTENT,
  EDIT_DISTANCE_CONTENT,
  FENWICK_CONTENT,
  FLOYD_CONTENT,
  HASH_TABLE_CONTENT,
  HUFFMAN_CONTENT,
  KMP_CONTENT,
  KNAPSACK_CONTENT,
  LCS_CONTENT,
  LIS_CONTENT,
  LONGEST_PALINDROME_CONTENT,
  MANACHER_CONTENT,
  MATRIX_CHAIN_CONTENT,
  MAX_FLOW_CONTENT,
  N_QUEENS_CONTENT,
  PERMUTATIONS_CONTENT,
  RABIN_KARP_CONTENT,
  SEGMENT_TREE_CONTENT,
  TARJAN_CONTENT,
  TRIE_CONTENT,
  UNION_FIND_CONTENT,
} from './newAlgorithms'
import {
  BIPARTITE_MATCHING_CONTENT,
  CLIMBING_STAIRS_CONTENT,
  COIN_CHANGE_CONTENT,
  GENERATE_PARENTHESES_CONTENT,
  HOUSE_ROBBER_CONTENT,
  ISLANDS_CONTENT,
  LONGEST_UNIQUE_SUBSTRING_CONTENT,
  LRU_CACHE_CONTENT,
  MAX_SUBARRAY_CONTENT,
  SLIDING_WINDOW_MAX_CONTENT,
  SUBSETS_CONTENT,
  UNIQUE_PATHS_CONTENT,
} from './leetcode'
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
  knapsack: KNAPSACK_CONTENT,
  lcs: LCS_CONTENT,
  'edit-distance': EDIT_DISTANCE_CONTENT,
  lis: LIS_CONTENT,
  'matrix-chain': MATRIX_CHAIN_CONTENT,
  'longest-palindrome': LONGEST_PALINDROME_CONTENT,
  kmp: KMP_CONTENT,
  'rabin-karp': RABIN_KARP_CONTENT,
  manacher: MANACHER_CONTENT,
  permutations: PERMUTATIONS_CONTENT,
  'n-queens': N_QUEENS_CONTENT,
  'combination-sum': COMBINATION_SUM_CONTENT,
  'activity-selection': ACTIVITY_SELECTION_CONTENT,
  huffman: HUFFMAN_CONTENT,
  'hash-table': HASH_TABLE_CONTENT,
  'avl-tree': AVL_CONTENT,
  trie: TRIE_CONTENT,
  'segment-tree': SEGMENT_TREE_CONTENT,
  'fenwick-tree': FENWICK_CONTENT,
  'union-find': UNION_FIND_CONTENT,
  'floyd-warshall': FLOYD_CONTENT,
  'tarjan-scc': TARJAN_CONTENT,
  'max-flow': MAX_FLOW_CONTENT,
  'a-star': A_STAR_CONTENT,
  'bipartite-matching': BIPARTITE_MATCHING_CONTENT,
  islands: ISLANDS_CONTENT,
  'sliding-window-max': SLIDING_WINDOW_MAX_CONTENT,
  'longest-unique-substring': LONGEST_UNIQUE_SUBSTRING_CONTENT,
  'max-subarray': MAX_SUBARRAY_CONTENT,
  'climbing-stairs': CLIMBING_STAIRS_CONTENT,
  'house-robber': HOUSE_ROBBER_CONTENT,
  'coin-change': COIN_CHANGE_CONTENT,
  'unique-paths': UNIQUE_PATHS_CONTENT,
  subsets: SUBSETS_CONTENT,
  'generate-parentheses': GENERATE_PARENTHESES_CONTENT,
  'lru-cache': LRU_CACHE_CONTENT,
}

export const getContent = (slug: string) => CONTENT[slug]
