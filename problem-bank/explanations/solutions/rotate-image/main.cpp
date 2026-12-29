#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void rotate(vector<vector<int>>& matrix) {
    //@ flip
    int n = matrix.size();
    for (int r = 0; r < n; r++) {
        for (int c = r + 1; c < n; c++) swap(matrix[r][c], matrix[c][r]);
    }
    //@ turn
    for (auto& row : matrix) reverse(row.begin(), row.end());
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> matrix(rows, vector<int>(cols));
    for (auto& row : matrix) {
        for (int& cell : row) cin >> cell;
    }
    rotate(matrix);
    for (const auto& row : matrix) {
        for (int c = 0; c < cols; c++) cout << (c > 0 ? " " : "") << row[c];
        cout << "\n";
    }
//@ -
}
