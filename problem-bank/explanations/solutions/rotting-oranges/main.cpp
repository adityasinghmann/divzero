#include <iostream>
#include <vector>
using namespace std;

const int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

int minutesToRot(vector<vector<int>> grid) {
    //@ start
    int rows = grid.size(), cols = grid[0].size(), fresh = 0, minutes = 0;
    vector<pair<int, int>> wave;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] == 2) wave.push_back({r, c});
            if (grid[r][c] == 1) fresh++;
        }
    }
    //@ minute
    while (fresh > 0 && !wave.empty()) {
        minutes++;
        vector<pair<int, int>> next;
        //@ spread
        for (auto [r, c] : wave) {
            for (auto& [dr, dc] : STEPS) {
                int y = r + dr, x = c + dc;
                if (y < 0 || x < 0 || y == rows || x == cols) continue;
                if (grid[y][x] != 1) continue;
                grid[y][x] = 2;
                fresh--;
                next.push_back({y, x});
            }
        }
        //@ next
        wave = next;
    //@ -
    }
    //@ done
    return fresh == 0 ? minutes : -1;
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
    cout << minutesToRot(grid) << "\n";
//@ -
}
