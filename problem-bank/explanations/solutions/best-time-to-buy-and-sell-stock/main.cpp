#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int bestProfit(const vector<int>& prices) {
    //@ start
    int cheapest = prices[0], best = 0;
    for (int price : prices) {
        //@ sell
        best = max(best, price - cheapest);
        //@ buy
        cheapest = min(cheapest, price);
    //@ -
    }
    //@ done
    return best;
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
