#include <iostream>
#include <string>
#include <vector>
using namespace std;

string possible(const vector<string>& board, int r, int c) {
    //@ digits
    string left;
    for (char digit = '1'; digit <= '9'; digit++) {
        bool free = true;
        for (int k = 0; k < 9; k++) {
            char box = board[r / 3 * 3 + k / 3][c / 3 * 3 + k % 3];
            if (board[r][k] == digit || board[k][c] == digit) free = false;
            if (box == digit) free = false;
        }
        if (free) left += digit;
    }
    return left;
//@ -
}

bool solve(vector<string>& board) {
    //@ pick
    int row = -1, col = -1;
    string fewest = "123456789+";
    for (int r = 0; r < 9; r++) {
        for (int c = 0; c < 9; c++) {
            if (board[r][c] != '.') continue;
            string digits = possible(board, r, c);
            if (digits.size() < fewest.size()) row = r, col = c, fewest = digits;
        }
    }
    //@ full
    if (row < 0) return true;
    for (char digit : fewest) {
        //@ choose
        board[row][col] = digit;
        //@ deeper
        if (solve(board)) return true;
        //@ undo
        board[row][col] = '.';
    //@ -
    }
    //@ stuck
    return false;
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
    solve(board);
    for (const string& row : board) cout << row << "\n";
//@ -
}
