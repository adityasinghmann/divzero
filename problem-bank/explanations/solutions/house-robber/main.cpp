#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int rob(const vector<int>& money) {
    //@ start
    int n = money.size();
    vector<int> best(n + 1);
    best[0] = 0;
    best[1] = money[0];
    //@ loop
    for (int i = 2; i <= n; i++) {
        //@ choose
        int skip = best[i - 1];
        int take = best[i - 2] + money[i - 1];
        best[i] = max(skip, take);
    //@ -
    }
    //@ done
    return best[n];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> money(n);
    for (int& x : money) cin >> x;
    cout << rob(money) << "\n";
//@ -
}
