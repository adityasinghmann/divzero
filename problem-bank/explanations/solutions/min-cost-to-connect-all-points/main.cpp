#include <algorithm>
#include <climits>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;

int connectAll(const vector<pair<int, int>>& points) {
    //@ start
    int n = points.size(), total = 0;
    vector<int> cost(n, INT_MAX);
    vector<bool> inside(n, false);
    cost[0] = 0;
    for (int round = 0; round < n; round++) {
        //@ pick
        int p = -1;
        for (int q = 0; q < n; q++) {
            if (!inside[q] && (p == -1 || cost[q] < cost[p])) p = q;
        }
        inside[p] = true;
        total += cost[p];
        //@ update
        for (int q = 0; q < n; q++) {
            int dx = abs(points[p].first - points[q].first);
            int dy = abs(points[p].second - points[q].second);
            if (!inside[q]) cost[q] = min(cost[q], dx + dy);
        }
    //@ -
    }
    //@ done
    return total;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<pair<int, int>> points(n);
    for (auto& [x, y] : points) cin >> x >> y;
    cout << connectAll(points) << "\n";
//@ -
}
