#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int bestProfit(const vector<int>& prices) {
    //@ first
    const int IMPOSSIBLE = -1000000000;
    int n = prices.size();
    vector<int> hold(n), sold(n), rest(n);
    hold[0] = -prices[0];
    sold[0] = IMPOSSIBLE;
    rest[0] = 0;
    //@ day
    for (int d = 1; d < n; d++) {
        //@ hold
        hold[d] = max(hold[d - 1], rest[d - 1] - prices[d]);
        //@ sold
        sold[d] = hold[d - 1] + prices[d];
        //@ rest
        rest[d] = max(rest[d - 1], sold[d - 1]);
    //@ -
    }
    //@ done
    return max(sold[n - 1], rest[n - 1]);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> prices(n);
    for (int& x : prices) cin >> x;
    cout << bestProfit(prices) << "\n";
//@ -
}
