#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<int> meet(const vector<int>& parent, const vector<pair<int, int>>& queries) {
    //@ depth
    int n = parent.size();
    vector<int> depth(n), out;
    for (int x = 1; x < n; x++) depth[x] = depth[parent[x]] + 1;
    //@ double
    vector<vector<int>> up = {parent};
    while ((1 << up.size()) < n) {
        const vector<int>& half = up.back();
        vector<int> next(n);
        for (int x = 0; x < n; x++) next[x] = half[half[x]];
        up.push_back(next);
    }
    for (auto [a, b] : queries) {
        //@ deeper
        if (depth[a] < depth[b]) swap(a, b);
        //@ level
        for (int k = 0; k < (int)up.size(); k++) {
            if (((depth[a] - depth[b]) >> k) & 1) a = up[k][a];
        }
        //@ jump
        for (int k = up.size() - 1; k >= 0; k--) {
            if (up[k][a] != up[k][b]) {
                a = up[k][a];
                b = up[k][b];
            }
        }
        //@ answer
        out.push_back(a == b ? a : parent[a]);
    //@ -
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> parent(n + 1);  // the root is its own parent
    for (int i = 1; i <= n; i++) cin >> parent[i];
    int count;
    cin >> count;
    vector<pair<int, int>> queries(count);
    for (auto& [a, b] : queries) cin >> a >> b;
    for (int answer : meet(parent, queries)) cout << answer << "\n";
//@ -
}
