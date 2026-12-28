#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

const int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

int countIslands(const vector<string>& grid) {
    //@ start
    int rows = grid.size(), cols = grid[0].size(), count = 0;
    vector<vector<int>> island(rows, vector<int>(cols, 0));
    queue<pair<int, int>> waiting;
    //@ scan
    for (int i = 0; i < rows * cols; i++) {
        int r0 = i / cols, c0 = i % cols;
        if (grid[r0][c0] == '0' || island[r0][c0]) continue;
        //@ new
        count++;
        island[r0][c0] = count;
        waiting.push({r0, c0});
        //@ take
        while (!waiting.empty()) {
            auto [r, c] = waiting.front();
            waiting.pop();
            //@ spread
            for (auto& [dr, dc] : STEPS) {
                int y = r + dr, x = c + dc;
                if (y < 0 || x < 0 || y == rows || x == cols) continue;
                if (grid[y][x] == '0' || island[y][x]) continue;
                island[y][x] = count;
                waiting.push({y, x});
            }
        //@ -
        }
    }
    //@ done
    return count;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<string> grid(rows);
    for (string& row : grid) cin >> row;
    cout << countIslands(grid) << "\n";
//@ -
}
