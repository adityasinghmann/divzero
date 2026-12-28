#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<pair<int, int>> critical(int n, const vector<pair<int, int>>& cables) {
    //@ graph
    vector<vector<int>> linked(n + 1);
    for (auto [a, b] : cables) {
        linked[a].push_back(b);
        linked[b].push_back(a);
    }
    vector<int> number(n + 1, 0), from(n + 1, 0), order;
    vector<pair<int, int>> waiting = {{1, 0}};
    //@ take
    while (!waiting.empty()) {
        auto [v, source] = waiting.back();
        waiting.pop_back();
        if (number[v] != 0) continue;
        //@ enter
        order.push_back(v);
        number[v] = order.size();
        from[v] = source;
        for (int w : linked[v]) {
            if (number[w] == 0) waiting.push_back({w, v});
        }
    //@ -
    }
    //@ back
    vector<int> low = number;
    vector<pair<int, int>> found;
    for (int i = n - 1; i > 0; i--) {
        int v = order[i];
        for (int w : linked[v]) {
            if (w != from[v]) low[v] = min(low[v], low[w]);
        }
        //@ decide
        if (low[v] == number[v]) found.push_back({min(v, from[v]), max(v, from[v])});
    //@ -
    }
    //@ done
    sort(found.begin(), found.end());
    return found;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<pair<int, int>> cables(m);
    for (auto& [a, b] : cables) cin >> a >> b;
    vector<pair<int, int>> found = critical(n, cables);
    if (found.empty()) cout << "EMPTY\n";
    for (auto [u, v] : found) cout << u << " " << v << "\n";
//@ -
}
