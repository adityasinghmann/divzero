#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int shortestTour(const vector<vector<int>>& cost) {
    //@ table
    const int NONE = 1000000000;
    int n = cost.size(), all = (1 << n) - 1;
    vector<vector<int>> best(all + 1, vector<int>(n, NONE));
    best[1][0] = 0;
    //@ states
    for (int seen = 1; seen <= all; seen += 2) {
        for (int last = 0; last < n; last++) {
            if (best[seen][last] == NONE) continue;
            //@ go
            for (int next = 1; next < n; next++) {
                if (seen >> next & 1) continue;
                int total = best[seen][last] + cost[last][next];
                int more = seen | 1 << next;
                best[more][next] = min(best[more][next], total);
            }
        //@ -
        }
    }
    //@ home
    int answer = NONE;
    for (int last = 1; last < n; last++) {
        answer = min(answer, best[all][last] + cost[last][0]);
    }
    return answer;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n >> n;
    vector<vector<int>> cost(n, vector<int>(n));
    for (auto& row : cost) {
        for (int& cell : row) cin >> cell;
    }
    cout << shortestTour(cost) << "\n";
//@ -
}
