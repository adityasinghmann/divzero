#include <iostream>
#include <queue>
#include <vector>
using namespace std;

const int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

vector<pair<int, int>> bothOceans(const vector<vector<int>>& h) {
    //@ start
    int rows = h.size(), cols = h[0].size();
    vector<vector<vector<bool>>> wet(2, vector<vector<bool>>(rows, vector<bool>(cols)));
    //@ ocean
    for (int ocean = 0; ocean < 2; ocean++) {
        queue<pair<int, int>> waiting;
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                bool coast = ocean == 0 ? r * c == 0 : r == rows - 1 || c == cols - 1;
                if (coast) {
                    wet[ocean][r][c] = true;
                    waiting.push({r, c});
                }
            }
        }
        //@ take
        while (!waiting.empty()) {
            auto [r, c] = waiting.front();
            waiting.pop();
            //@ climb
            for (auto& [dr, dc] : STEPS) {
                int y = r + dr, x = c + dc;
                if (y < 0 || x < 0 || y == rows || x == cols) continue;
                if (wet[ocean][y][x] || h[y][x] < h[r][c]) continue;
                wet[ocean][y][x] = true;
                waiting.push({y, x});
            }
        //@ -
        }
    }
    //@ done
    vector<pair<int, int>> both;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (wet[0][r][c] && wet[1][r][c]) both.push_back({r, c});
        }
    }
    return both;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> h(rows, vector<int>(cols));
    for (auto& row : h) {
        for (int& cell : row) cin >> cell;
    }
    for (auto [r, c] : bothOceans(h)) cout << r << " " << c << "\n";
//@ -
}
