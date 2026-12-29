#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

const long long MOD = 1000000007;

long long power(long long base, long long exp) {
    //@ power
    long long result = 1;
    for (; exp > 0; exp /= 2) {
        if (exp % 2 == 1) result = result * base % MOD;
        base = base * base % MOD;
    }
    return result;
//@ -
}

vector<long long> choose(const vector<pair<int, int>>& queries) {
    //@ start
    int most = 0;
    for (auto [n, k] : queries) most = max(most, n);
    vector<long long> fact(most + 1, 1), undo(most + 1, 1), out;
    //@ factorials
    for (int i = 1; i <= most; i++) fact[i] = fact[i - 1] * i % MOD;
    //@ inverse
    undo[most] = power(fact[most], MOD - 2);
    //@ backwards
    for (int i = most; i > 0; i--) undo[i - 1] = undo[i] * i % MOD;
    for (auto [n, k] : queries) {
        //@ query
        if (k > n) out.push_back(0);
        else out.push_back(fact[n] * undo[k] % MOD * undo[n - k] % MOD);
    //@ -
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int count;
    cin >> count;
    vector<pair<int, int>> queries(count);
    for (auto& [n, k] : queries) cin >> n >> k;
    for (long long answer : choose(queries)) cout << answer << "\n";
//@ -
}
