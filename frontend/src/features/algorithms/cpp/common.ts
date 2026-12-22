/** 统一加 C++17 参考实现需要的头文件和命名空间。 */
export const cpp = (source: string) =>
  `#include <bits/stdc++.h>\nusing namespace std;\n\n${source.trim()}\n`
