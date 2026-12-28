#include <iostream>
#include <vector>
using namespace std;

const int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

vector<vector<int>> nearestZero(const vector<vector<int>>& matrix) {
    //@ start
    int rows = matrix.size(), cols = matrix[0].size(), steps = 0;
    vector<vector<int>> distance(rows, vector<int>(cols, -1));
    vector<pair<int, int>> ring;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (matrix[r][c] == 0) {
                distance[r][c] = 0;
                ring.push_back({r, c});
            }
        }
    }
    //@ ring
    while (!ring.empty()) {
        steps++;
        vector<pair<int, int>> next;
        //@ spread
        for (auto [r, c] : ring) {
            for (auto& [dr, dc] : STEPS) {
                int y = r + dr, x = c + dc;
                if (y < 0 || x < 0 || y == rows || x == cols) continue;
                if (distance[y][x] != -1) continue;
                distance[y][x] = steps;
                next.push_back({y, x});
            }
        }
        //@ next
        ring = next;
    //@ -
    }
    //@ done
    return distance;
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
    for (const auto& row : nearestZero(matrix)) {
        for (int c = 0; c < cols; c++) cout << (c > 0 ? " " : "") << row[c];
        cout << "\n";
    }
//@ -
}
