#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int countPrimes(int n) {
    //@ start
    vector<bool> prime(max(n, 2), true);
    prime[0] = prime[1] = false;
    for (int p = 2; p * p < n; p++) {
        //@ skip
        if (!prime[p]) continue;
        //@ cross
        for (int k = p * p; k < n; k += p) prime[k] = false;
    //@ -
    }
    //@ done
    return count(prime.begin(), prime.end(), true);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    cout << (n < 3 ? 0 : countPrimes(n)) << "\n";
//@ -
}
