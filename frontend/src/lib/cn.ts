import { clsx, type ClassValue } from 'clsx'

/** 合并 className，过滤假值。 */
export function cn(...inputs: ClassValue[]) {
  return clsx(inputs)
}
