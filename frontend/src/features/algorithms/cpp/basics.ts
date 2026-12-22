import { cpp } from './common'

export const BASICS_CPP: Record<string, string> = {
  'bubble-sort': cpp(`
void bubbleSort(vector<int>& a) {
    int n = a.size();
    for (int i = 0; i < n - 1; ++i) {
        bool swapped = false;
        for (int j = 0; j < n - 1 - i; ++j) {
            if (a[j] > a[j + 1]) {
                swap(a[j], a[j + 1]);
                swapped = true;
            }
        }
        if (!swapped) break;
    }
}
`),
  'selection-sort': cpp(`
void selectionSort(vector<int>& a) {
    int n = a.size();
    for (int i = 0; i < n - 1; ++i) {
        int minIndex = i;
        for (int j = i + 1; j < n; ++j) {
            if (a[j] < a[minIndex]) minIndex = j;
        }
        if (minIndex != i) swap(a[i], a[minIndex]);
    }
}
`),
  'insertion-sort': cpp(`
void insertionSort(vector<int>& a) {
    for (int i = 1; i < (int)a.size(); ++i) {
        int key = a[i], j = i - 1;
        while (j >= 0 && a[j] > key) {
            a[j + 1] = a[j];
            --j;
        }
        a[j + 1] = key;
    }
}
`),
  'merge-sort': cpp(`
void mergeSort(vector<int>& a, int lo, int hi) {
    if (lo >= hi) return;
    int mid = lo + (hi - lo) / 2;
    mergeSort(a, lo, mid);
    mergeSort(a, mid + 1, hi);
    vector<int> tmp;
    int i = lo, j = mid + 1;
    while (i <= mid && j <= hi) {
        tmp.push_back(a[i] <= a[j] ? a[i++] : a[j++]);
    }
    while (i <= mid) tmp.push_back(a[i++]);
    while (j <= hi) tmp.push_back(a[j++]);
    for (int k = lo; k <= hi; ++k) a[k] = tmp[k - lo];
}
`),
  'quick-sort': cpp(`
void quickSort(vector<int>& a, int lo, int hi) {
    if (lo >= hi) return;
    int pivot = a[hi], i = lo - 1;
    for (int j = lo; j < hi; ++j) {
        if (a[j] <= pivot) swap(a[++i], a[j]);
    }
    swap(a[i + 1], a[hi]);
    int p = i + 1;
    quickSort(a, lo, p - 1);
    quickSort(a, p + 1, hi);
}
`),
  'heap-sort': cpp(`
void siftDown(vector<int>& a, int i, int n) {
    while (true) {
        int largest = i, left = 2 * i + 1, right = 2 * i + 2;
        if (left < n && a[left] > a[largest]) largest = left;
        if (right < n && a[right] > a[largest]) largest = right;
        if (largest == i) break;
        swap(a[i], a[largest]);
        i = largest;
    }
}

void heapSort(vector<int>& a) {
    int n = a.size();
    for (int i = n / 2 - 1; i >= 0; --i) siftDown(a, i, n);
    for (int end = n - 1; end > 0; --end) {
        swap(a[0], a[end]);
        siftDown(a, 0, end);
    }
}
`),
  'shell-sort': cpp(`
void shellSort(vector<int>& a) {
    int n = a.size();
    for (int gap = n / 2; gap > 0; gap /= 2) {
        for (int i = gap; i < n; ++i) {
            int x = a[i], j = i;
            while (j >= gap && a[j - gap] > x) {
                a[j] = a[j - gap];
                j -= gap;
            }
            a[j] = x;
        }
    }
}
`),
  'counting-sort': cpp(`
vector<int> countingSort(const vector<int>& a) {
    if (a.empty()) return {};
    int mn = *min_element(a.begin(), a.end());
    int mx = *max_element(a.begin(), a.end());
    vector<int> count(mx - mn + 1, 0);
    for (int x : a) ++count[x - mn];
    vector<int> out;
    out.reserve(a.size());
    for (int i = 0; i < (int)count.size(); ++i) {
        for (int k = 0; k < count[i]; ++k) out.push_back(i + mn);
    }
    return out;
}
`),
  'binary-search': cpp(`
int binarySearch(const vector<int>& a, int target) {
    int lo = 0, hi = (int)a.size() - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == target) return mid;
        if (a[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}
`),
  'linear-search': cpp(`
int linearSearch(const vector<int>& a, int target) {
    for (int i = 0; i < (int)a.size(); ++i) {
        if (a[i] == target) return i;
    }
    return -1;
}
`),
  'sliding-window-max': cpp(`
vector<int> slidingWindowMax(const vector<int>& a, int k) {
    deque<int> q;
    vector<int> ans;
    for (int i = 0; i < (int)a.size(); ++i) {
        while (!q.empty() && a[q.back()] <= a[i]) q.pop_back();
        q.push_back(i);
        if (q.front() <= i - k) q.pop_front();
        if (i >= k - 1) ans.push_back(a[q.front()]);
    }
    return ans;
}
`),
  'longest-unique-substring': cpp(`
int longestUniqueSubstring(const string& s) {
    unordered_map<char, int> last;
    int left = 0, best = 0;
    for (int right = 0; right < (int)s.size(); ++right) {
        auto it = last.find(s[right]);
        if (it != last.end() && it->second >= left) left = it->second + 1;
        last[s[right]] = right;
        best = max(best, right - left + 1);
    }
    return best;
}
`),
  'max-subarray': cpp(`
int maxSubarray(const vector<int>& a) {
    if (a.empty()) return 0;
    int best = a[0], ending = a[0];
    for (int i = 1; i < (int)a.size(); ++i) {
        ending = max(a[i], ending + a[i]);
        best = max(best, ending);
    }
    return best;
}
`),
}
