#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int cheapestPath(const vector<vector<int>>& grid) {
    //@ table
    const int WALL = 1000000000;
    int rows = grid.size(), cols = grid[0].size();
    vector<vector<int>> cost(rows, vector<int>(cols));
    //@ cells
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            //@ first
            if (r == 0 && c == 0) {
                cost[r][c] = grid[r][c];
            //@ cheaper
            } else {
                int above = r > 0 ? cost[r - 1][c] : WALL;
                int left = c > 0 ? cost[r][c - 1] : WALL;
                cost[r][c] = grid[r][c] + min(above, left);
            }
        //@ -
        }
    }
    //@ done
    return cost[rows - 1][cols - 1];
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
    cout << cheapestPath(grid) << "\n";
//@ -
}
