#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

long long countPaths(const vector<vector<int>>& grid) {
    //@ table
    int rows = grid.size(), cols = grid[0].size();
    vector<vector<long long>> ways(rows, vector<long long>(cols, 0));
    //@ cells
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            //@ blocked
            if (grid[r][c] == 1) {
                ways[r][c] = 0;
            //@ first
            } else if (r == 0 && c == 0) {
                ways[r][c] = 1;
            //@ add
            } else {
                long long above = r > 0 ? ways[r - 1][c] : 0;
                long long left = c > 0 ? ways[r][c - 1] : 0;
                ways[r][c] = above + left;
            }
        //@ -
        }
    }
    //@ done
    return ways[rows - 1][cols - 1];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> grid(rows, vector<int>(cols));
    for (auto& row : grid) {
        for (int& cell : row) cin >> cell;
    }
    cout << countPaths(grid) << "\n";
//@ -
}
