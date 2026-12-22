import type { Token, TokenKind } from './tokenizePython'

const KEYWORDS = new Set([
  'alignas', 'alignof', 'auto', 'bool', 'break', 'case', 'catch', 'char', 'const',
  'constexpr', 'continue', 'default', 'delete', 'do', 'double', 'else', 'enum',
  'explicit', 'extern', 'false', 'float', 'for', 'friend', 'if', 'inline', 'int',
  'long', 'namespace', 'new', 'noexcept', 'nullptr', 'operator', 'private',
  'protected', 'public', 'return', 'short', 'signed', 'sizeof', 'static', 'struct',
  'switch', 'template', 'this', 'throw', 'true', 'try', 'typedef', 'typename',
  'union', 'unsigned', 'using', 'virtual', 'void', 'volatile', 'while',
])

const BUILTINS = new Set([
  'string', 'vector', 'array', 'deque', 'list', 'queue', 'priority_queue', 'stack',
  'pair', 'greater', 'unordered_map', 'unordered_set', 'map', 'set', 'function',
  'sort', 'min', 'max', 'swap', 'abs', 'fill', 'reverse', 'iota', 'find',
  'INT_MAX', 'min_element', 'max_element', 'numeric_limits', 'size_t',
])

const PATTERN =
  /(\/\/[^\n]*)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(\b\d+(?:\.\d+)?[fFlLuU]*\b)|([A-Za-z_][A-Za-z0-9_]*)/g

/** 只读 C++ 参考代码的够用高亮，不追求完整语法解析。 */
export function tokenizeCpp(line: string): Token[] {
  if (line.trimStart().startsWith('#')) {
    return [{ text: line, kind: 'trace' }]
  }

  const tokens: Token[] = []
  let cursor = 0
  let match: RegExpExecArray | null
  PATTERN.lastIndex = 0

  while ((match = PATTERN.exec(line)) !== null) {
    if (match.index > cursor) {
      tokens.push({ text: line.slice(cursor, match.index), kind: 'plain' })
    }

    const [full, comment, string, number, word] = match
    if (comment !== undefined) {
      tokens.push({ text: full, kind: 'comment' })
      return tokens
    }
    if (string !== undefined) {
      tokens.push({ text: full, kind: 'string' })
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
