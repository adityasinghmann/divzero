#include <iostream>
#include <vector>
using namespace std;

int place(int n, int row, vector<bool>& columns, vector<bool>& falling,
          vector<bool>& rising) {
    //@ full
    if (row == n) return 1;
    int ways = 0;
    for (int c = 0; c < n; c++) {
        //@ free
        if (columns[c] || falling[row - c + n] || rising[row + c]) continue;
        //@ choose
        columns[c] = falling[row - c + n] = rising[row + c] = true;
        //@ deeper
        ways += place(n, row + 1, columns, falling, rising);
        //@ undo
        columns[c] = falling[row - c + n] = rising[row + c] = false;
    //@ -
    }
    //@ back
    return ways;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<bool> columns(n), falling(2 * n), rising(2 * n);
    cout << place(n, 0, columns, falling, rising) << "\n";
//@ -
}
