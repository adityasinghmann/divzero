#include <array>
#include <functional>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

vector<int> merge(const vector<vector<int>>& lists) {
    //@ start
    priority_queue<array<int, 3>, vector<array<int, 3>>, greater<>> heap;
    for (int i = 0; i < (int)lists.size(); i++) {
        if (!lists[i].empty()) heap.push({lists[i][0], i, 0});
    }
    vector<int> out;
    while (!heap.empty()) {
        //@ take
        auto [value, i, place] = heap.top();
        heap.pop();
        out.push_back(value);
        //@ next
        if (place + 1 < (int)lists[i].size()) {
            heap.push({lists[i][place + 1], i, place + 1});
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
    int k;
    cin >> k;
    vector<vector<int>> lists(k);
    for (auto& list : lists) {
        int size;
        cin >> size;
        list.resize(size);
        for (int& x : list) cin >> x;
    }
    vector<int> all = merge(lists);
    if (all.empty()) cout << "EMPTY";
    for (int x : all) cout << x << " ";
    cout << "\n";
//@ -
}
