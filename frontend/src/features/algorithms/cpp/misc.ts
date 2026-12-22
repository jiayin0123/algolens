import { cpp } from './common'

export const MISC_CPP: Record<string, string> = {
  kmp: cpp(`
vector<int> prefixFunction(const string& p) {
    int m = p.size();
    vector<int> pi(m, 0);
    for (int i = 1; i < m; ++i) {
        int j = pi[i - 1];
        while (j > 0 && p[i] != p[j]) j = pi[j - 1];
        if (p[i] == p[j]) ++j;
        pi[i] = j;
    }
    return pi;
}

vector<int> kmpSearch(const string& text, const string& pattern) {
    vector<int> matches;
    if (pattern.empty()) return matches;
    vector<int> pi = prefixFunction(pattern);
    int j = 0;
    for (int i = 0; i < (int)text.size(); ++i) {
        while (j > 0 && text[i] != pattern[j]) j = pi[j - 1];
        if (text[i] == pattern[j]) ++j;
        if (j == (int)pattern.size()) {
            matches.push_back(i - j + 1);
            j = pi[j - 1];
        }
    }
    return matches;
}
`),
  'rabin-karp': cpp(`
vector<int> rabinKarp(const string& text, const string& pattern) {
    vector<int> matches;
    int n = text.size(), m = pattern.size();
    if (m == 0 || m > n) return matches;
    const long long MOD = 1000000007LL, BASE = 257;
    long long highPow = 1;
    for (int i = 0; i < m - 1; ++i) highPow = highPow * BASE % MOD;
    long long patternHash = 0, windowHash = 0;
    for (int i = 0; i < m; ++i) {
        patternHash = (patternHash * BASE + pattern[i]) % MOD;
        windowHash = (windowHash * BASE + text[i]) % MOD;
    }
    for (int start = 0; start + m <= n; ++start) {
        if (start > 0) {
            windowHash = (windowHash - text[start - 1] * highPow % MOD + MOD) % MOD;
            windowHash = (windowHash * BASE + text[start + m - 1]) % MOD;
        }
        if (windowHash == patternHash && text.compare(start, m, pattern) == 0) {
            matches.push_back(start);
        }
    }
    return matches;
}
`),
  manacher: cpp(`
string longestPalindromeManacher(const string& s) {
    if (s.empty()) return "";
    string t = "#";
    for (char c : s) {
        t += c;
        t += "#";
    }
    int n = t.size(), center = 0, right = 0, best = 0;
    vector<int> radius(n, 0);
    for (int i = 0; i < n; ++i) {
        if (i < right) {
            int mirror = 2 * center - i;
            radius[i] = mirror >= 0 ? min(right - i, radius[mirror]) : 0;
        }
        while (i - radius[i] - 1 >= 0 && i + radius[i] + 1 < n &&
               t[i - radius[i] - 1] == t[i + radius[i] + 1]) {
            ++radius[i];
        }
        if (i + radius[i] > right) {
            center = i;
            right = i + radius[i];
        }
        if (radius[i] > radius[best]) best = i;
    }
    int length = radius[best];
    return s.substr((best - length) / 2, length);
}
`),
  permutations: cpp(`
void permuteDfs(vector<int>& nums, int start, vector<vector<int>>& out) {
    if (start == (int)nums.size()) {
        out.push_back(nums);
        return;
    }
    for (int i = start; i < (int)nums.size(); ++i) {
        swap(nums[start], nums[i]);
        permuteDfs(nums, start + 1, out);
        swap(nums[start], nums[i]);
    }
}

vector<vector<int>> permutations(vector<int> nums) {
    vector<vector<int>> out;
    permuteDfs(nums, 0, out);
    return out;
}
`),
  'n-queens': cpp(`
bool canPlace(const vector<string>& board, int row, int col, int n) {
    for (int i = 0; i < row; ++i) {
        if (board[i][col] == 'Q') return false;
    }
    for (int i = row - 1, j = col - 1; i >= 0 && j >= 0; --i, --j) {
        if (board[i][j] == 'Q') return false;
    }
    for (int i = row - 1, j = col + 1; i >= 0 && j < n; --i, ++j) {
        if (board[i][j] == 'Q') return false;
    }
    return true;
}

void solveNQueens(int row, int n, vector<string>& board, vector<vector<string>>& out) {
    if (row == n) {
        out.push_back(board);
        return;
    }
    for (int col = 0; col < n; ++col) {
        if (!canPlace(board, row, col, n)) continue;
        board[row][col] = 'Q';
        solveNQueens(row + 1, n, board, out);
        board[row][col] = '.';
    }
}

vector<vector<string>> solveNQueens(int n) {
    vector<string> board(n, string(n, '.'));
    vector<vector<string>> out;
    solveNQueens(0, n, board, out);
    return out;
}
`),
  'combination-sum': cpp(`
void combinationDfs(const vector<int>& candidates, int start, int remain,
                    vector<int>& path, vector<vector<int>>& out) {
    if (remain == 0) {
        out.push_back(path);
        return;
    }
    for (int i = start; i < (int)candidates.size(); ++i) {
        if (candidates[i] > remain) break;
        path.push_back(candidates[i]);
        combinationDfs(candidates, i, remain - candidates[i], path, out);
        path.pop_back();
    }
}

vector<vector<int>> combinationSum(vector<int> candidates, int target) {
    sort(candidates.begin(), candidates.end());
    vector<vector<int>> out;
    vector<int> path;
    combinationDfs(candidates, 0, target, path, out);
    return out;
}
`),
  subsets: cpp(`
void subsetDfs(const vector<int>& nums, int start, vector<int>& path,
               vector<vector<int>>& out) {
    out.push_back(path);
    for (int i = start; i < (int)nums.size(); ++i) {
        path.push_back(nums[i]);
        subsetDfs(nums, i + 1, path, out);
        path.pop_back();
    }
}

vector<vector<int>> subsets(const vector<int>& nums) {
    vector<vector<int>> out;
    vector<int> path;
    subsetDfs(nums, 0, path, out);
    return out;
}
`),
  'generate-parentheses': cpp(`
void parenDfs(int opened, int closed, int n, string& path, vector<string>& out) {
    if ((int)path.size() == 2 * n) {
        out.push_back(path);
        return;
    }
    if (opened < n) {
        path.push_back('(');
        parenDfs(opened + 1, closed, n, path, out);
        path.pop_back();
    }
    if (closed < opened) {
        path.push_back(')');
        parenDfs(opened, closed + 1, n, path, out);
        path.pop_back();
    }
}

vector<string> generateParentheses(int n) {
    vector<string> out;
    string path;
    parenDfs(0, 0, n, path, out);
    return out;
}
`),
  'activity-selection': cpp(`
struct Interval {
    int start, end;
};

int maxActivities(vector<Interval> intervals) {
    sort(intervals.begin(), intervals.end(), [](const Interval& a, const Interval& b) {
        return a.end != b.end ? a.end < b.end : a.start < b.start;
    });
    int count = 0, lastEnd = -1;
    for (const auto& interval : intervals) {
        if (interval.start >= lastEnd) {
            ++count;
            lastEnd = interval.end;
        }
    }
    return count;
}
`),
  huffman: cpp(`
int huffman(vector<int> frequencies) {
    priority_queue<int, vector<int>, greater<int>> pq(
        frequencies.begin(), frequencies.end());
    int total = 0;
    while (pq.size() > 1) {
        int a = pq.top();
        pq.pop();
        int b = pq.top();
        pq.pop();
        total += a + b;
        pq.push(a + b);
    }
    return total;
}
`),
}
