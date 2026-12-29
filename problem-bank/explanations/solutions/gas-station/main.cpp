#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int bestStart(const vector<int>& gas, const vector<int>& cost) {
    //@ start
    int start = 0, tank = 0, total = 0;
    for (int i = 0; i < (int)gas.size(); i++) {
        //@ drive
        tank += gas[i] - cost[i];
        total += gas[i] - cost[i];
        //@ empty
        if (tank < 0) {
            start = i + 1;
            tank = 0;
        }
    //@ -
    }
    //@ done
    return total >= 0 ? start : -1;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> gas(n), cost(n);
    for (int& x : gas) cin >> x;
    cin >> n;
    for (int& x : cost) cin >> x;
    cout << bestStart(gas, cost) << "\n";
//@ -
}
