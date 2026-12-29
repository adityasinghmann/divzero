#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

const long long MOD = 1000000007, BASE = 31;

bool repeated(const string& s, int size) {
    //@ first
    long long hash = 0, top = 1;
    for (int i = 0; i < size; i++) hash = (hash * BASE + s[i] - 'a' + 1) % MOD;
    for (int i = 1; i < size; i++) top = top * BASE % MOD;
    unordered_map<long long, vector<int>> seen;
    seen[hash].push_back(0);
    for (int i = 1; i + size <= (int)s.size(); i++) {
        //@ roll
        hash = (hash + MOD - (s[i - 1] - 'a' + 1) * top % MOD) % MOD;
        hash = (hash * BASE + s[i + size - 1] - 'a' + 1) % MOD;
        //@ compare
        for (int j : seen[hash]) {
            if (s.compare(i, size, s, j, size) == 0) return true;
        }
        //@ remember
        seen[hash].push_back(i);
    //@ -
    }
    //@ nothing
    return false;
//@ -
}

int longest(const string& s) {
    //@ start
    int low = 0, high = s.size();
    while (high - low > 1) {
        //@ middle
        int mid = (low + high) / 2;
        //@ shift
        if (repeated(s, mid)) low = mid;
        else high = mid;
    //@ -
    }
    //@ done
    return low;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << longest(s) << "\n";
//@ -
}
