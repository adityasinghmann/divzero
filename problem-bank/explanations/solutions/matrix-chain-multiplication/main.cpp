#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int cheapestOrder(const vector<int>& dims) {
    //@ single
    int n = (int)dims.size() - 1;
    vector<vector<int>> cost(n, vector<int>(n, 0));
    //@ piece
    for (int length = 2; length <= n; length++) {
        for (int i = 0; i + length <= n; i++) {
            int j = i + length - 1;
            cost[i][j] = 1000000000;
            //@ split
            for (int k = i; k < j; k++) {
                int join = dims[i] * dims[k + 1] * dims[j + 1];
                int total = cost[i][k] + cost[k + 1][j] + join;
                cost[i][j] = min(cost[i][j], total);
            }
        //@ -
        }
    }
    //@ done
    return cost[0][n - 1];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> dims(n);
    for (int& x : dims) cin >> x;
    cout << cheapestOrder(dims) << "\n";
//@ -
}
