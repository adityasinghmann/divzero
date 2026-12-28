#include <iostream>
#include <vector>
using namespace std;

//@ find
int find(vector<int>& parent, int x) {
    while (parent[x] != x) {
        parent[x] = parent[parent[x]];
        x = parent[x];
    }
    return x;
}
//@ -

pair<int, int> extraEdge(const vector<pair<int, int>>& edges) {
    //@ start
    vector<int> parent(edges.size() + 1);
    for (size_t point = 0; point < parent.size(); point++) parent[point] = point;
    //@ take
    for (auto [u, v] : edges) {
        int a = find(parent, u), b = find(parent, v);
        //@ same
        if (a == b) return {u, v};
        //@ join
        parent[a] = b;
    //@ -
    }
    //@ never
    return {0, 0};
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m;
    cin >> m;
    vector<pair<int, int>> edges(m);
    for (auto& [a, b] : edges) cin >> a >> b;
    auto [u, v] = extraEdge(edges);
    cout << u << " " << v << "\n";
//@ -
}
