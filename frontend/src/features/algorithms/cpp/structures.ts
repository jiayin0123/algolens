import { cpp } from './common'

export const STRUCTURES_CPP: Record<string, string> = {
  stack: cpp(`
bool isValid(const string& s) {
    unordered_map<char, char> pairs{{')', '('}, {']', '['}, {'}', '{'}};
    vector<char> st;
    for (char c : s) {
        if (pairs.count(c)) {
            if (st.empty() || st.back() != pairs[c]) return false;
            st.pop_back();
        } else {
            st.push_back(c);
        }
    }
    return st.empty();
}
`),
  queue: cpp(`
int lastRemaining(int n, int k) {
    queue<int> q;
    for (int i = 1; i <= n; ++i) q.push(i);
    while (q.size() > 1) {
        for (int i = 0; i < k - 1; ++i) {
            q.push(q.front());
            q.pop();
        }
        q.pop();
    }
    return q.front();
}
`),
  'linked-list': cpp(`
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int v) : val(v), next(nullptr) {}
};

ListNode* reverseList(ListNode* head) {
    ListNode* prev = nullptr;
    while (head) {
        ListNode* next = head->next;
        head->next = prev;
        prev = head;
        head = next;
    }
    return prev;
}
`),
  bst: cpp(`
struct TreeNode {
    int val;
    TreeNode *left = nullptr, *right = nullptr;
    TreeNode(int v) : val(v) {}
};

TreeNode* insert(TreeNode* root, int val) {
    if (!root) return new TreeNode(val);
    if (val < root->val) root->left = insert(root->left, val);
    else root->right = insert(root->right, val);
    return root;
}
`),
  'red-black-tree': cpp(`
struct RBNode {
    int key;
    bool red = true;
    RBNode *left = nullptr, *right = nullptr;
    RBNode(int k) : key(k) {}
};

bool isRed(RBNode* n) { return n && n->red; }

RBNode* rotateLeft(RBNode* h) {
    RBNode* x = h->right;
    h->right = x->left;
    x->left = h;
    x->red = h->red;
    h->red = true;
    return x;
}

RBNode* rotateRight(RBNode* h) {
    RBNode* x = h->left;
    h->left = x->right;
    x->right = h;
    x->red = h->red;
    h->red = true;
    return x;
}

void flipColors(RBNode* h) {
    h->red = !h->red;
    if (h->left) h->left->red = !h->left->red;
    if (h->right) h->right->red = !h->right->red;
}

RBNode* insert(RBNode* h, int key) {
    if (!h) return new RBNode(key);
    if (key < h->key) h->left = insert(h->left, key);
    else h->right = insert(h->right, key);
    if (isRed(h->right) && !isRed(h->left)) h = rotateLeft(h);
    if (isRed(h->left) && isRed(h->left->left)) h = rotateRight(h);
    if (isRed(h->left) && isRed(h->right)) flipColors(h);
    return h;
}
`),
  heap: cpp(`
void heapInsert(vector<int>& heap, int value) {
    heap.push_back(value);
    int i = (int)heap.size() - 1;
    while (i > 0) {
        int parent = (i - 1) / 2;
        if (heap[parent] >= heap[i]) break;
        swap(heap[parent], heap[i]);
        i = parent;
    }
}
`),
  'hash-table': cpp(`
class HashTableChaining {
    vector<vector<int>> buckets;
    int size;
public:
    explicit HashTableChaining(int n = 7) : buckets(n), size(n) {}

    void insert(int key) {
        buckets[key % size].push_back(key);
    }

    bool contains(int key) const {
        const auto& chain = buckets[key % size];
        return find(chain.begin(), chain.end(), key) != chain.end();
    }
};
`),
  'avl-tree': cpp(`
struct AVLNode {
    int key, height = 1;
    AVLNode *left = nullptr, *right = nullptr;
    AVLNode(int k) : key(k) {}
};

int height(AVLNode* n) { return n ? n->height : 0; }

void refresh(AVLNode* n) {
    n->height = 1 + max(height(n->left), height(n->right));
}

int balance(AVLNode* n) {
    return n ? height(n->left) - height(n->right) : 0;
}

AVLNode* rotateRight(AVLNode* y) {
    AVLNode* x = y->left;
    y->left = x->right;
    x->right = y;
    refresh(y);
    refresh(x);
    return x;
}

AVLNode* rotateLeft(AVLNode* x) {
    AVLNode* y = x->right;
    x->right = y->left;
    y->left = x;
    refresh(x);
    refresh(y);
    return y;
}

AVLNode* insert(AVLNode* n, int key) {
    if (!n) return new AVLNode(key);
    if (key < n->key) n->left = insert(n->left, key);
    else n->right = insert(n->right, key);
    refresh(n);
    int b = balance(n);
    if (b > 1 && key < n->left->key) return rotateRight(n);
    if (b > 1 && key > n->left->key) {
        n->left = rotateLeft(n->left);
        return rotateRight(n);
    }
    if (b < -1 && key > n->right->key) return rotateLeft(n);
    if (b < -1 && key < n->right->key) {
        n->right = rotateRight(n->right);
        return rotateLeft(n);
    }
    return n;
}
`),
  trie: cpp(`
struct TrieNode {
    array<TrieNode*, 26> next{};
    bool terminal = false;
};

class Trie {
    TrieNode* root = new TrieNode();
public:
    void insert(const string& word) {
        TrieNode* node = root;
        for (char c : word) {
            int i = c - 'a';
            if (!node->next[i]) node->next[i] = new TrieNode();
            node = node->next[i];
        }
        node->terminal = true;
    }

    bool search(const string& word) const {
        const TrieNode* node = root;
        for (char c : word) {
            int i = c - 'a';
            if (!node->next[i]) return false;
            node = node->next[i];
        }
        return node->terminal;
    }
};
`),
  'segment-tree': cpp(`
class SegmentTree {
    int n;
    vector<int> tree;
    const vector<int>& a;

    void build(int node, int l, int r) {
        if (l == r) {
            tree[node] = a[l];
            return;
        }
        int mid = (l + r) / 2;
        build(node * 2, l, mid);
        build(node * 2 + 1, mid + 1, r);
        tree[node] = tree[node * 2] + tree[node * 2 + 1];
    }

public:
    explicit SegmentTree(const vector<int>& values)
        : n(values.size()), tree(4 * max(1, n)), a(values) {
        build(1, 0, n - 1);
    }

    int query(int node, int l, int r, int ql, int qr) const {
        if (qr < l || r < ql) return 0;
        if (ql <= l && r <= qr) return tree[node];
        int mid = (l + r) / 2;
        return query(node * 2, l, mid, ql, qr) +
               query(node * 2 + 1, mid + 1, r, ql, qr);
    }

    void add(int node, int l, int r, int index, int delta) {
        tree[node] += delta;
        if (l == r) return;
        int mid = (l + r) / 2;
        if (index <= mid) add(node * 2, l, mid, index, delta);
        else add(node * 2 + 1, mid + 1, r, index, delta);
    }
};
`),
  'fenwick-tree': cpp(`
struct Fenwick {
    int n;
    vector<int> bit;
    explicit Fenwick(int n) : n(n), bit(n + 1, 0) {}

    void add(int i, int delta) {
        for (; i <= n; i += i & -i) bit[i] += delta;
    }

    int prefixSum(int i) const {
        int total = 0;
        for (; i > 0; i -= i & -i) total += bit[i];
        return total;
    }
};
`),
  'union-find': cpp(`
struct DSU {
    vector<int> parent, sz;
    explicit DSU(int n) : parent(n), sz(n, 1) {
        iota(parent.begin(), parent.end(), 0);
    }

    int find(int x) {
        while (x != parent[x]) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }

    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        parent[b] = a;
        sz[a] += sz[b];
        return true;
    }
};
`),
  'lru-cache': cpp(`
class LRUCache {
    int capacity;
    list<pair<int, int>> order;
    unordered_map<int, list<pair<int, int>>::iterator> pos;
public:
    explicit LRUCache(int capacity) : capacity(capacity) {}

    int get(int key) {
        auto it = pos.find(key);
        if (it == pos.end()) return -1;
        order.splice(order.begin(), order, it->second);
        return it->second->second;
    }

    void put(int key, int value) {
        auto it = pos.find(key);
        if (it != pos.end()) {
            it->second->second = value;
            order.splice(order.begin(), order, it->second);
            return;
        }
        if ((int)order.size() == capacity) {
            int old = order.back().first;
            order.pop_back();
            pos.erase(old);
        }
        order.emplace_front(key, value);
        pos[key] = order.begin();
    }
};
`),
}
