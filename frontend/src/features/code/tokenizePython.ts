export type TokenKind = 'plain' | 'keyword' | 'builtin' | 'string' | 'number' | 'comment' | 'trace'

export interface Token {
  text: string
  kind: TokenKind
}

const KEYWORDS = new Set([
  'def',
  'return',
  'for',
  'in',
  'if',
  'elif',
  'else',
  'while',
  'not',
  'and',
  'or',
  'True',
  'False',
  'None',
  'break',
  'continue',
  'pass',
  'import',
  'from',
  'as',
  'with',
  'lambda',
  'try',
  'except',
  'finally',
  'class',
  'yield',
  'global',
  'assert',
  'raise',
])

const BUILTINS = new Set([
  'len',
  'range',
  'print',
  'min',
  'max',
  'sum',
  'sorted',
  'enumerate',
  'zip',
  'list',
  'dict',
  'set',
  'int',
  'str',
  'float',
  'abs',
  'append',
  'pop',
  'insert',
])

/** 注释：整行吞掉；trace.* 单独一类，因为它不该和算法逻辑抢注意力 */
const PATTERN =
  /(#[^\n]*)|('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")|(trace\.[a-z_]+)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)/g

/**
 * 极简 Python 词法切分——只做"够用的高亮"，不做完整解析。
 * 代码面板是只读展示，用不上真正的 parser；引 Prism/Shiki 属于过度设计。
 */
export function tokenizePython(line: string): Token[] {
  const tokens: Token[] = []
  let cursor = 0
  let match: RegExpExecArray | null
  PATTERN.lastIndex = 0

  while ((match = PATTERN.exec(line)) !== null) {
    if (match.index > cursor) {
      tokens.push({ text: line.slice(cursor, match.index), kind: 'plain' })
    }

    const [full, comment, string, trace, number, word] = match

    if (comment !== undefined) {
      tokens.push({ text: full, kind: 'comment' })
      return tokens
    }
    if (string !== undefined) {
      tokens.push({ text: full, kind: 'string' })
    } else if (trace !== undefined) {
      tokens.push({ text: full, kind: 'trace' })
    } else if (number !== undefined) {
      tokens.push({ text: full, kind: 'number' })
    } else if (word !== undefined) {
      const kind: TokenKind = KEYWORDS.has(word)
        ? 'keyword'
        : BUILTINS.has(word)
          ? 'builtin'
          : 'plain'
      tokens.push({ text: full, kind })
    }

    cursor = match.index + full.length
  }

  if (cursor < line.length) {
    tokens.push({ text: line.slice(cursor), kind: 'plain' })
  }
  return tokens
}
