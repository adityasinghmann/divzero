#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<pair<int, int>> merge(vector<pair<int, int>>& intervals) {
    //@ sort
    sort(intervals.begin(), intervals.end());
    vector<pair<int, int>> out;
    for (auto [start, end] : intervals) {
        //@ join
        if (!out.empty() && start <= out.back().second) {
            out.back().second = max(out.back().second, end);
        //@ new
        } else {
            out.push_back({start, end});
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
    vector<pair<int, int>> intervals(n);
    for (auto& [start, end] : intervals) cin >> start >> end;
    for (auto [start, end] : merge(intervals)) cout << start << " " << end << "\n";
//@ -
}
