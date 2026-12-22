import { cpp } from './common'

export const GRAPHS_CPP: Record<string, string> = {
  bfs: cpp(`
vector<int> bfs(const vector<vector<int>>& adj, int start) {
    int n = adj.size();
    vector<int> order;
    vector<char> seen(n, false);
    queue<int> q;
    q.push(start);
    seen[start] = true;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        order.push_back(u);
        for (int v : adj[u]) {
            if (seen[v]) continue;
            seen[v] = true;
            q.push(v);
        }
    }
    return order;
}
`),
  dfs: cpp(`
void dfs(const vector<vector<int>>& adj, int u, vector<char>& seen, vector<int>& order) {
    seen[u] = true;
    order.push_back(u);
    for (int v : adj[u]) {
        if (!seen[v]) dfs(adj, v, seen, order);
    }
}

vector<int> dfsOrder(const vector<vector<int>>& adj, int start) {
    vector<char> seen(adj.size(), false);
    vector<int> order;
    dfs(adj, start, seen, order);
    return order;
}
`),
  dijkstra: cpp(`
vector<int> dijkstra(const vector<vector<pair<int, int>>>& g, int start) {
    const int INF = 1e9;
    int n = g.size();
    vector<int> dist(n, INF);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;
    dist[start] = 0;
    pq.push({0, start});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d != dist[u]) continue;
        for (auto [v, w] : g[u]) {
            if (d + w < dist[v]) {
                dist[v] = d + w;
                pq.push({dist[v], v});
            }
        }
    }
    return dist;
}
`),
  prim: cpp(`
int prim(const vector<vector<pair<int, int>>>& g, int start) {
    const int INF = 1e9;
    int n = g.size();
    vector<int> best(n, INF);
    vector<char> used(n, false);
    int total = 0;
    best[start] = 0;
    for (int step = 0; step < n; ++step) {
        int u = -1;
        for (int i = 0; i < n; ++i) {
            if (!used[i] && (u == -1 || best[i] < best[u])) u = i;
        }
        if (u == -1 || best[u] == INF) break;
        used[u] = true;
        total += best[u];
        for (auto [v, w] : g[u]) {
            if (!used[v] && w < best[v]) best[v] = w;
        }
    }
    return total;
}
`),
  kruskal: cpp(`
struct Edge {
    int u, v, w;
};

int kruskal(int n, vector<Edge> edges) {
    sort(edges.begin(), edges.end(), [](const Edge& a, const Edge& b) {
        return a.w < b.w;
    });
    vector<int> parent(n);
    iota(parent.begin(), parent.end(), 0);
    function<int(int)> find = [&](int x) {
        return parent[x] == x ? x : parent[x] = find(parent[x]);
    };
    int total = 0;
    for (const auto& e : edges) {
        int a = find(e.u), b = find(e.v);
        if (a != b) {
            parent[a] = b;
            total += e.w;
        }
    }
    return total;
}
`),
  'topological-sort': cpp(`
vector<int> topoSort(const vector<vector<int>>& adj) {
    int n = adj.size();
    vector<int> indegree(n, 0);
    for (int u = 0; u < n; ++u) {
        for (int v : adj[u]) ++indegree[v];
    }
    queue<int> q;
    for (int i = 0; i < n; ++i) {
        if (indegree[i] == 0) q.push(i);
    }
    vector<int> order;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        order.push_back(u);
        for (int v : adj[u]) {
            if (--indegree[v] == 0) q.push(v);
        }
    }
    return order;
}
`),
  'bellman-ford': cpp(`
struct Edge {
    int u, v, w;
};

vector<int> bellmanFord(int n, const vector<Edge>& edges, int start) {
    const int INF = 1e9;
    vector<int> dist(n, INF);
    dist[start] = 0;
    for (int i = 0; i < n - 1; ++i) {
        bool changed = false;
        for (const auto& e : edges) {
            if (dist[e.u] != INF && dist[e.u] + e.w < dist[e.v]) {
                dist[e.v] = dist[e.u] + e.w;
                changed = true;
            }
        }
        if (!changed) break;
    }
    return dist;
}
`),
  'floyd-warshall': cpp(`
vector<vector<int>> floydWarshall(vector<vector<int>> dist) {
    const int INF = 1e9;
    int n = dist.size();
    for (int k = 0; k < n; ++k) {
        for (int i = 0; i < n; ++i) {
            if (dist[i][k] == INF) continue;
            for (int j = 0; j < n; ++j) {
                if (dist[k][j] == INF) continue;
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j]);
            }
        }
    }
    return dist;
}
`),
  'tarjan-scc': cpp(`
void tarjanDfs(int u, const vector<vector<int>>& adj, vector<int>& disc,
               vector<int>& low, vector<int>& st, vector<char>& onStack,
               int& timer, vector<vector<int>>& components) {
    disc[u] = low[u] = ++timer;
    st.push_back(u);
    onStack[u] = true;
    for (int v : adj[u]) {
        if (!disc[v]) {
            tarjanDfs(v, adj, disc, low, st, onStack, timer, components);
            low[u] = min(low[u], low[v]);
        } else if (onStack[v]) {
            low[u] = min(low[u], disc[v]);
        }
    }
    if (low[u] == disc[u]) {
        vector<int> component;
        while (true) {
            int v = st.back();
            st.pop_back();
            onStack[v] = false;
            component.push_back(v);
            if (v == u) break;
        }
        components.push_back(component);
    }
}

vector<vector<int>> tarjanSCC(const vector<vector<int>>& adj) {
    int n = adj.size(), timer = 0;
    vector<int> disc(n, 0), low(n, 0), st;
    vector<char> onStack(n, false);
    vector<vector<int>> components;
    for (int i = 0; i < n; ++i) {
        if (!disc[i]) tarjanDfs(i, adj, disc, low, st, onStack, timer, components);
    }
    return components;
}
`),
  'max-flow': cpp(`
int maxFlow(vector<vector<int>> capacity, int source, int sink) {
    int n = capacity.size(), total = 0;
    while (true) {
        vector<int> parent(n, -1);
        queue<int> q;
        q.push(source);
        parent[source] = source;
        while (!q.empty() && parent[sink] == -1) {
            int u = q.front();
            q.pop();
            for (int v = 0; v < n; ++v) {
                if (parent[v] == -1 && capacity[u][v] > 0) {
                    parent[v] = u;
                    q.push(v);
                }
            }
        }
        if (parent[sink] == -1) break;
        int add = INT_MAX;
        for (int v = sink; v != source; v = parent[v]) {
            add = min(add, capacity[parent[v]][v]);
        }
        for (int v = sink; v != source; v = parent[v]) {
            capacity[parent[v]][v] -= add;
            capacity[v][parent[v]] += add;
        }
        total += add;
    }
    return total;
}
`),
  'a-star': cpp(`
// h[v] 是 v 到目标的启发式估计；可采纳时 A* 才保证最短路
vector<int> aStar(const vector<vector<pair<int, int>>>& g, int start,
                  int goal, const vector<int>& h) {
    const int INF = 1e9;
    vector<int> dist(g.size(), INF), parent(g.size(), -1);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> open;
    dist[start] = 0;
    open.push({h[start], start});
    while (!open.empty()) {
        auto [f, u] = open.top();
        open.pop();
        if (f > dist[u] + h[u]) continue;
        if (u == goal) break;
        for (auto [v, w] : g[u]) {
            if (dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                parent[v] = u;
                open.push({dist[v] + h[v], v});
            }
        }
    }
    if (dist[goal] == INF) return {};
    vector<int> path;
    for (int v = goal; v != -1; v = parent[v]) path.push_back(v);
    reverse(path.begin(), path.end());
    return path;
}
`),
  'bipartite-matching': cpp(`
bool augment(int u, const vector<vector<int>>& g, vector<int>& matchRight,
             vector<char>& seen) {
    for (int v : g[u]) {
        if (seen[v]) continue;
        seen[v] = true;
        if (matchRight[v] == -1 || augment(matchRight[v], g, matchRight, seen)) {
            matchRight[v] = u;
            return true;
        }
    }
    return false;
}

int maxBipartiteMatching(const vector<vector<int>>& g, int leftCount, int rightCount) {
    vector<int> matchRight(rightCount, -1);
    int total = 0;
    for (int u = 0; u < leftCount; ++u) {
        vector<char> seen(rightCount, false);
        if (augment(u, g, matchRight, seen)) ++total;
    }
    return total;
}
`),
  islands: cpp(`
void flood(vector<vector<char>>& grid, int r, int c) {
    if (r < 0 || r >= (int)grid.size() || c < 0 || c >= (int)grid[0].size() ||
        grid[r][c] != '1') return;
    grid[r][c] = '2';
    flood(grid, r + 1, c);
    flood(grid, r - 1, c);
    flood(grid, r, c + 1);
    flood(grid, r, c - 1);
}

int numIslands(vector<vector<char>> grid) {
    if (grid.empty()) return 0;
    int count = 0;
    for (int r = 0; r < (int)grid.size(); ++r) {
        for (int c = 0; c < (int)grid[r].size(); ++c) {
            if (grid[r][c] != '1') continue;
            ++count;
            flood(grid, r, c);
        }
    }
    return count;
}
`),
}
