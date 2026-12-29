#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int fewestRooms(const vector<pair<int, int>>& meetings) {
    //@ sort
    vector<int> starts, ends;
    for (auto [start, end] : meetings) {
        starts.push_back(start);
        ends.push_back(end);
    }
    sort(starts.begin(), starts.end());
    sort(ends.begin(), ends.end());
    int rooms = 0, first = 0;
    for (int start : starts) {
        //@ reuse
        if (ends[first] <= start) {
            first++;
        //@ open
        } else {
            rooms++;
        }
    //@ -
    }
    //@ done
    return rooms;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<pair<int, int>> meetings(n);
    for (auto& [start, end] : meetings) cin >> start >> end;
    cout << fewestRooms(meetings) << "\n";
//@ -
}
