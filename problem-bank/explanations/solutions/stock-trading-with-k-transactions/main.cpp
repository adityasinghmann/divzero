#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int bestProfit(int k, const vector<int>& prices) {
    //@ table
    int n = prices.size();
    vector<vector<int>> profit(k + 1, vector<int>(n, 0));
    //@ trade
    for (int t = 1; t <= k; t++) {
        int bought = -prices[0];
        //@ day
        for (int d = 1; d < n; d++) {
            //@ sell
            profit[t][d] = max(profit[t][d - 1], bought + prices[d]);
            //@ buy
            bought = max(bought, profit[t - 1][d] - prices[d]);
        //@ -
        }
    }
    //@ done
    return profit[k][n - 1];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k;
    cin >> k;
    int n;
    cin >> n;
    vector<int> prices(n);
    for (int& x : prices) cin >> x;
    cout << bestProfit(k, prices) << "\n";
//@ -
}
