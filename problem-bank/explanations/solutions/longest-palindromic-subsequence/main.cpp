#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int longestPalindrome(const string& s) {
    //@ table
    int n = s.size();
    vector<vector<int>> keep(n, vector<int>(n, 0));
    for (int i = 0; i < n; i++) keep[i][i] = 1;
    //@ cells
    for (int l = n - 1; l >= 0; l--) {
        for (int r = l + 1; r < n; r++) {
            //@ same
            if (s[l] == s[r]) {
                keep[l][r] = keep[l + 1][r - 1] + 2;
            //@ differ
            } else {
                keep[l][r] = max(keep[l + 1][r], keep[l][r - 1]);
            }
        //@ -
        }
    }
    //@ done
    return keep[0][n - 1];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << longestPalindrome(s) << "\n";
//@ -
}
