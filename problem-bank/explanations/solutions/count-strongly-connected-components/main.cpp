#include <iostream>
#include <vector>
using namespace std;

int components(int n, const vector<pair<int, int>>& edges) {
    //@ graph
    vector<vector<int>> ahead(n + 1), back(n + 1);
    for (auto [u, v] : edges) {
        ahead[u].push_back(v);
        back[v].push_back(u);
    }
    vector<bool> seen(n + 1, false);
    vector<int> finished;
    //@ take
    for (int start = 1; start <= n; start++) {
        vector<pair<int, bool>> waiting = {{start, false}};
        while (!waiting.empty()) {
            auto [v, leaving] = waiting.back();
            waiting.pop_back();
            //@ leave
            if (leaving) {
                finished.push_back(v);
            //@ enter
            } else if (!seen[v]) {
                seen[v] = true;
                waiting.push_back({v, true});
                for (int w : ahead[v]) {
                    if (!seen[w]) waiting.push_back({w, false});
                }
            }
        //@ -
        }
    }
    //@ again
    vector<int> group(n + 1, 0);
    int groups = 0;
    for (int i = n - 1; i >= 0; i--) {
        if (group[finished[i]] != 0) continue;
        //@ new
        group[finished[i]] = ++groups;
        vector<int> waiting = {finished[i]};
        //@ flood
        while (!waiting.empty()) {
            int v = waiting.back();
            waiting.pop_back();
            for (int w : back[v]) {
                if (group[w] != 0) continue;
                group[w] = groups;
                waiting.push_back(w);
            }
        }
    //@ -
    }
    //@ done
    return groups;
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
    cout << components(n, edges) << "\n";
//@ -
}
