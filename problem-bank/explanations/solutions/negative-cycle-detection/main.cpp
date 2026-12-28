#include <iostream>
#include <vector>
using namespace std;

struct Edge {
    int from, to, w;
};

bool negativeCycle(int n, const vector<Edge>& edges) {
    //@ start
    vector<long long> cost(n + 1, 0);
    //@ round
    for (int round = 1; round <= n; round++) {
        bool changed = false;
        //@ relax
        for (auto [u, v, w] : edges) {
            if (cost[u] + w < cost[v]) {
                cost[v] = cost[u] + w;
                changed = true;
            }
        }
        //@ calm
        if (!changed) return false;
    //@ -
    }
    //@ done
    return true;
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
    cout << (negativeCycle(n, edges) ? "true" : "false") << "\n";
//@ -
}
