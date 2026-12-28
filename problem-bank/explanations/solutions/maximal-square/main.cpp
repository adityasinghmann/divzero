#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int largestSquare(const vector<string>& matrix) {
    //@ table
    int rows = matrix.size(), cols = matrix[0].size();
    vector<vector<int>> side(rows + 1, vector<int>(cols + 1, 0));
    int best = 0;
    //@ cells
    for (int r = 1; r <= rows; r++) {
        for (int c = 1; c <= cols; c++) {
            //@ zero
            if (matrix[r - 1][c - 1] == '0') {
                side[r][c] = 0;
            //@ grow
            } else {
                int above = side[r - 1][c], left = side[r][c - 1];
                int corner = side[r - 1][c - 1];
                side[r][c] = 1 + min({above, left, corner});
                best = max(best, side[r][c]);
            }
        //@ -
        }
    }
    //@ done
    return best * best;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<string> matrix(rows);
    for (string& row : matrix) cin >> row;
    cout << largestSquare(matrix) << "\n";
//@ -
}
