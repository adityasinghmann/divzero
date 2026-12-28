#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int commonLength(const string& a, const string& b) {
    //@ table
    int n = a.size(), m = b.size();
    vector<vector<int>> length(n + 1, vector<int>(m + 1, 0));
    //@ cells
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            //@ same
            if (a[i - 1] == b[j - 1]) {
                length[i][j] = length[i - 1][j - 1] + 1;
            //@ differ
            } else {
                length[i][j] = max(length[i - 1][j], length[i][j - 1]);
            }
        //@ -
        }
    }
    //@ done
    return length[n][m];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string a, b;
    cin >> a >> b;
    cout << commonLength(a, b) << "\n";
//@ -
}
