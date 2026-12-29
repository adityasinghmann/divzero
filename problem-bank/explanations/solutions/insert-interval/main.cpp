#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<pair<int, int>> insert(const vector<pair<int, int>>& intervals, int s, int e) {
    //@ start
    vector<pair<int, int>> out;
    size_t i = 0, n = intervals.size();
    //@ before
    while (i < n && intervals[i].second < s) out.push_back(intervals[i++]);
    //@ join
    while (i < n && intervals[i].first <= e) {
        s = min(s, intervals[i].first);
        e = max(e, intervals[i].second);
        i++;
    }
    //@ place
    out.push_back({s, e});
    //@ after
    while (i < n) out.push_back(intervals[i++]);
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
    int s, e;
    cin >> s >> e;
    for (auto [start, end] : insert(intervals, s, e)) {
        cout << start << " " << end << "\n";
    }
//@ -
}
