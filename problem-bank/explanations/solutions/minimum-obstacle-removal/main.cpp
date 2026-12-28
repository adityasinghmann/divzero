#include <deque>
#include <iostream>
#include <vector>
using namespace std;

const int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

int fewestRemovals(const vector<vector<int>>& grid) {
    //@ start
    const int FAR = 1000000000;
    int rows = grid.size(), cols = grid[0].size();
    vector<vector<int>> removed(rows, vector<int>(cols, FAR));
    removed[0][0] = 0;
    deque<pair<int, int>> line = {{0, 0}};
    //@ take
    while (!line.empty()) {
        auto [r, c] = line.front();
        line.pop_front();
        //@ spread
        for (auto& [dr, dc] : STEPS) {
            int y = r + dr, x = c + dc;
            if (y < 0 || x < 0 || y == rows || x == cols) continue;
            int total = removed[r][c] + grid[y][x];
            if (total >= removed[y][x]) continue;
            removed[y][x] = total;
            if (grid[y][x] == 0) line.push_front({y, x});
            else line.push_back({y, x});
        }
    //@ -
    }
    //@ done
    return removed[rows - 1][cols - 1];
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
    cout << fewestRemovals(grid) << "\n";
//@ -
}
