#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct Edge {
    int from, to, w;
};

int quietest(int n, const vector<Edge>& roads, int limit) {
    //@ start
    vector<vector<int>> dist(n + 1, vector<int>(n + 1, 1e9));
    for (int city = 1; city <= n; city++) dist[city][city] = 0;
    for (auto [a, b, length] : roads) dist[a][b] = dist[b][a] = length;
    //@ middle
    for (int k = 1; k <= n; k++) {
        //@ shorter
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= n; j++) {
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j]);
            }
        }
    //@ -
    }
    //@ count
    int best = 0, fewest = n;
    for (int city = 1; city <= n; city++) {
        int near = -1;
        for (int j = 1; j <= n; j++) near += dist[city][j] <= limit;
        if (near <= fewest) {
            best = city;
            fewest = near;
        }
    }
    //@ done
    return best;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<Edge> roads(m);
    for (auto& [from, to, w] : roads) cin >> from >> to >> w;
    int limit;
    cin >> limit;
    cout << quietest(n, roads, limit) << "\n";
//@ -
}
