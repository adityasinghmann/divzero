#include <iostream>
#include <queue>
#include <vector>
using namespace std;

bool twoGroups(int n, const vector<pair<int, int>>& edges) {
    //@ graph
    vector<vector<int>> linked(n + 1);
    for (auto [u, v] : edges) {
        linked[u].push_back(v);
        linked[v].push_back(u);
    }
    vector<int> group(n + 1, 0);
    queue<int> waiting;
    //@ begin
    for (int start = 1; start <= n; start++) {
        if (group[start] != 0) continue;
        group[start] = 1;
        waiting.push(start);
        //@ take
        while (!waiting.empty()) {
            int u = waiting.front();
            waiting.pop();
            //@ look
            for (int v : linked[u]) {
                if (group[v] == group[u]) return false;
                if (group[v] == 0) {
                    group[v] = 3 - group[u];
                    waiting.push(v);
                }
            }
        //@ -
        }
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
    vector<pair<int, int>> edges(m);
    for (auto& [a, b] : edges) cin >> a >> b;
    cout << (twoGroups(n, edges) ? "true" : "false") << "\n";
//@ -
}
