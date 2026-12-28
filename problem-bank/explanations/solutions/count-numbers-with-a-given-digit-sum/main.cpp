#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

long long countNumbers(const string& n, int s) {
    //@ table
    int m = n.size();
    vector<vector<long long>> free(m, vector<long long>(s + 1, 0));
    free[0][0] = 1;
    //@ fill
    for (int k = 1; k < m; k++) {
        for (int t = 0; t <= s; t++) {
            for (int x = 0; x <= min(9, t); x++) {
                free[k][t] += free[k - 1][t - x];
            }
        }
    }
    //@ digit
    long long total = 0;
    int left = s;
    for (int i = 0; i < m; i++) {
        int d = n[i] - '0', rest = m - 1 - i;
        //@ smaller
        for (int x = 0; x < d && x <= left; x++) {
            total += free[rest][left - x];
        }
        //@ follow
        left -= d;
        if (left < 0) return total;
    //@ -
    }
    //@ done
    return left == 0 ? total + 1 : total;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string n;
    int s;
    cin >> n >> s;
    cout << countNumbers(n, s) << "\n";
//@ -
}
