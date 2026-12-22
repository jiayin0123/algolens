import { BASICS_CPP } from './basics'
import { DP_CPP } from './dp'
import { GRAPHS_CPP } from './graphs'
import { MISC_CPP } from './misc'
import { STRUCTURES_CPP } from './structures'

export const CPP_CODE: Record<string, string> = {
  ...BASICS_CPP,
  ...STRUCTURES_CPP,
  ...GRAPHS_CPP,
  ...DP_CPP,
  ...MISC_CPP,
}

export function cppCodeFor(slug: string): string[] | null {
  const source = CPP_CODE[slug]
  if (!source) return null
  const lines = source.split('\n')
  if (lines[lines.length - 1] === '') lines.pop()
  return lines
}
