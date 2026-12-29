#include <algorithm>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

vector<vector<int>> closest(const vector<vector<int>>& points, int k) {
    //@ start
    priority_queue<vector<int>> heap;
    for (const auto& p : points) {
        //@ add
        heap.push({p[0] * p[0] + p[1] * p[1], p[0], p[1]});
        //@ drop
        if ((int)heap.size() > k) heap.pop();
    //@ -
    }
    //@ empty
    vector<vector<int>> out;
    while (!heap.empty()) {
        out.push_back(heap.top());
        heap.pop();
    }
    //@ turn
    reverse(out.begin(), out.end());
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    cin >> n;
    vector<vector<int>> points(n, vector<int>(2));
    for (auto& p : points) cin >> p[0] >> p[1];
    cin >> k;
    for (const auto& p : closest(points, k)) cout << p[1] << " " << p[2] << "\n";
//@ -
}
