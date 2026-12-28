#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

const int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

void capture(vector<string>& board) {
    //@ border
    int rows = board.size(), cols = board[0].size();
    vector<vector<bool>> safe(rows, vector<bool>(cols, false));
    queue<pair<int, int>> waiting;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            bool edge = r == 0 || c == 0 || r == rows - 1 || c == cols - 1;
            if (edge && board[r][c] == 'O') {
                safe[r][c] = true;
                waiting.push({r, c});
            }
        }
    }
    //@ take
    while (!waiting.empty()) {
        auto [r, c] = waiting.front();
        waiting.pop();
        //@ spread
        for (auto& [dr, dc] : STEPS) {
            int y = r + dr, x = c + dc;
            if (y < 0 || x < 0 || y == rows || x == cols) continue;
            if (board[y][x] == 'X' || safe[y][x]) continue;
            safe[y][x] = true;
            waiting.push({y, x});
        }
    //@ -
    }
    //@ flip
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (!safe[r][c]) board[r][c] = 'X';
        }
    }
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<string> board(rows);
    for (string& row : board) cin >> row;
    capture(board);
    for (const string& row : board) cout << row << "\n";
//@ -
}
