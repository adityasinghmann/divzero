#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool matches(const string& s, const string& pattern) {
    //@ table
    int n = s.size(), m = pattern.size();
    vector<vector<char>> ok(n + 1, vector<char>(m + 1, false));
    ok[0][0] = true;
    //@ cells
    for (int i = 0; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            char p = pattern[j - 1];
            //@ star
            if (p == '*') {
                char x = pattern[j - 2];
                bool more = i > 0 && (x == '.' || x == s[i - 1]) && ok[i - 1][j];
                ok[i][j] = ok[i][j - 2] || more;
            //@ single
            } else {
                ok[i][j] = i > 0 && (p == '.' || p == s[i - 1]) && ok[i - 1][j - 1];
            }
        //@ -
        }
    }
    //@ done
    return ok[n][m];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s, pattern;
    cin >> s >> pattern;
    cout << (matches(s, pattern) ? "true" : "false") << "\n";
//@ -
}
