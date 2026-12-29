#include <algorithm>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

long long richest(int k, long long w, vector<pair<int, int>>& projects) {
    //@ start
    sort(projects.begin(), projects.end());
    priority_queue<int> profits;
    size_t next = 0;
    for (int round = 0; round < k; round++) {
        //@ unlock
        while (next < projects.size() && projects[next].first <= w) {
            profits.push(projects[next].second);
            next++;
        }
        //@ stuck
        if (profits.empty()) break;
        //@ best
        w += profits.top();
        profits.pop();
    //@ -
    }
    //@ done
    return w;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k, n;
    long long w;
    cin >> k >> w >> n;
    vector<pair<int, int>> projects(n);
    for (auto& [needed, profit] : projects) cin >> needed >> profit;
    cout << richest(k, w, projects) << "\n";
//@ -
}
