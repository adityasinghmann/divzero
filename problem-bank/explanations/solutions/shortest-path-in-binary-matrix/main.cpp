#include <algorithm>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int shortestPath(const vector<vector<int>>& grid) {
    //@ start
    int n = grid.size();
    if (grid[0][0] == 1) return -1;
    vector<vector<int>> visited(n, vector<int>(n, 0));
    visited[0][0] = 1;
    queue<pair<int, int>> waiting;
    waiting.push({0, 0});
    //@ take
    while (!waiting.empty()) {
        auto [r, c] = waiting.front();
        waiting.pop();
        //@ goal
        if (r == n - 1 && c == n - 1) return visited[r][c];
        //@ spread
        for (int y = max(r - 1, 0); y <= min(r + 1, n - 1); y++) {
            for (int x = max(c - 1, 0); x <= min(c + 1, n - 1); x++) {
                if (grid[y][x] == 1 || visited[y][x]) continue;
                visited[y][x] = visited[r][c] + 1;
                waiting.push({y, x});
            }
        }
    //@ -
    }
    //@ none
    return -1;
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
    cout << shortestPath(grid) << "\n";
//@ -
}
