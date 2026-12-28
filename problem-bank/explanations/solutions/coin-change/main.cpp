#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int fewestCoins(const vector<int>& coins, int amount) {
    //@ start
    const int IMPOSSIBLE = 1000000000;
    vector<int> fewest(amount + 1, IMPOSSIBLE);
    fewest[0] = 0;
    //@ loop
    for (int a = 1; a <= amount; a++) {
        //@ coin
        for (int coin : coins) {
            //@ try
            if (coin <= a) {
                fewest[a] = min(fewest[a], fewest[a - coin] + 1);
            }
        //@ -
        }
    }
    //@ done
    return fewest[amount] < IMPOSSIBLE ? fewest[amount] : -1;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> coins(n);
    for (int& x : coins) cin >> x;
    int amount;
    cin >> amount;
    cout << fewestCoins(coins, amount) << "\n";
//@ -
}
