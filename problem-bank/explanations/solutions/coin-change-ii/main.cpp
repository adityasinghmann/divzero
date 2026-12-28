#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using Count = unsigned long long;

Count combinations(int amount, const vector<int>& coins) {
    //@ start
    int n = coins.size();
    vector<vector<Count>> ways(n + 1, vector<Count>(amount + 1, 0));
    ways[0][0] = 1;
    //@ coin
    for (int i = 1; i <= n; i++) {
        int coin = coins[i - 1];
        //@ amount
        for (int a = 0; a <= amount; a++) {
            //@ without
            ways[i][a] = ways[i - 1][a];
            //@ with
            if (coin <= a) {
                ways[i][a] += ways[i][a - coin];
            }
        //@ -
        }
    }
    //@ done
    return ways[n][amount];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int amount;
    cin >> amount;
    int n;
    cin >> n;
    vector<int> coins(n);
    for (int& x : coins) cin >> x;
    cout << combinations(amount, coins) << "\n";
//@ -
}
