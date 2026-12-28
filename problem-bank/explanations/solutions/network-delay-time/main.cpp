#include <algorithm>
#include <climits>
#include <functional>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

struct Edge {
    int from, to, w;
};

int lastArrival(int n, const vector<Edge>& edges, int start) {
    //@ graph
    vector<vector<pair<int, int>>> arrows(n + 1);
    for (auto [u, v, w] : edges) arrows[u].push_back({v, w});
    //@ start
    vector<int> best(n + 1, INT_MAX);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> waiting;
    best[start] = 0;
    waiting.push({0, start});
    //@ take
    while (!waiting.empty()) {
        auto [now, u] = waiting.top();
        waiting.pop();
        //@ stale
        if (now > best[u]) continue;
        //@ relax
        for (auto [v, w] : arrows[u]) {
            if (now + w < best[v]) {
                best[v] = now + w;
                waiting.push({best[v], v});
            }
        }
    //@ -
    }
    //@ done
    int last = *max_element(best.begin() + 1, best.end());
    return last == INT_MAX ? -1 : last;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<Edge> edges(m);
    for (auto& [from, to, w] : edges) cin >> from >> to >> w;
    int start;
    cin >> start;
    cout << lastArrival(n, edges, start) << "\n";
//@ -
}
