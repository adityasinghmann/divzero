#include <algorithm>
#include <array>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

vector<pair<int, int>> skyline(vector<array<int, 3>>& buildings) {
    //@ sort
    sort(buildings.begin(), buildings.end());
    vector<int> edges;
    for (auto [left, right, height] : buildings) {
        edges.push_back(left);
        edges.push_back(right);
    }
    sort(edges.begin(), edges.end());
    priority_queue<pair<int, int>> open;  // height, right edge
    vector<pair<int, int>> out;
    size_t next = 0;
    int before = 0;
    for (int x : edges) {
        //@ begin
        while (next < buildings.size() && buildings[next][0] <= x) {
            open.push({buildings[next][2], buildings[next][1]});
            next++;
        }
        //@ over
        while (!open.empty() && open.top().second <= x) open.pop();
        //@ report
        int height = open.empty() ? 0 : open.top().first;
        if (height != before) {
            out.push_back({x, height});
            before = height;
        }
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
    vector<array<int, 3>> buildings(n);
    for (auto& [left, right, height] : buildings) cin >> left >> right >> height;
    for (auto [x, height] : skyline(buildings)) cout << x << " " << height << "\n";
//@ -
}
