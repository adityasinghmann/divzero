#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int countSpellings(const string& s, const string& t) {
    //@ table
    const int MOD = 1000000007;
    int n = s.size(), m = t.size();
    vector<vector<int>> ways(n + 1, vector<int>(m + 1, 0));
    for (int i = 0; i <= n; i++) ways[i][0] = 1;
    //@ cells
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            //@ skip
            ways[i][j] = ways[i - 1][j];
            //@ use
            if (s[i - 1] == t[j - 1]) {
                ways[i][j] = (ways[i][j] + ways[i - 1][j - 1]) % MOD;
            }
        //@ -
        }
    }
    //@ done
    return ways[n][m];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s, t;
    cin >> s >> t;
    cout << countSpellings(s, t) << "\n";
//@ -
}
