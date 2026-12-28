#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int knapsack(int capacity, const vector<int>& weight, const vector<int>& value) {
    //@ start
    int n = weight.size();
    vector<vector<int>> best(n + 1, vector<int>(capacity + 1, 0));
    //@ item
    for (int i = 1; i <= n; i++) {
        int w = weight[i - 1], v = value[i - 1];
        //@ room
        for (int c = 0; c <= capacity; c++) {
            //@ leave
            best[i][c] = best[i - 1][c];
            //@ take
            if (w <= c) {
                best[i][c] = max(best[i][c], best[i - 1][c - w] + v);
            }
        //@ -
        }
    }
    //@ done
    return best[n][capacity];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int capacity, n;
    cin >> capacity >> n;
    vector<int> weight(n), value(n);
    for (int i = 0; i < n; i++) cin >> weight[i] >> value[i];
    cout << knapsack(capacity, weight, value) << "\n";
//@ -
}
