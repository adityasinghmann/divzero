#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int fewestRemovals(vector<pair<int, int>>& intervals) {
    //@ sort
    sort(intervals.begin(), intervals.end(),
         [](auto& a, auto& b) { return a.second < b.second; });
    int busy = -1, removed = 0;
    for (auto [start, end] : intervals) {
        //@ keep
        if (start >= busy) {
            busy = end;
        //@ remove
        } else {
            removed++;
        }
    //@ -
    }
    //@ done
    return removed;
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
    cout << fewestRemovals(intervals) << "\n";
//@ -
}
