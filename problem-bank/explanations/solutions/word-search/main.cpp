#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool spell(vector<string>& board, const string& word, int k, int r, int c) {
    //@ fits
    int rows = board.size(), cols = board[0].size();
    if (r < 0 || r >= rows || c < 0 || c >= cols) return false;
    if (board[r][c] != word[k]) return false;
    //@ last
    if (k + 1 == (int)word.size()) return true;
    //@ mark
    board[r][c] = '#';
    //@ around
    bool found = spell(board, word, k + 1, r, c + 1)
              || spell(board, word, k + 1, r + 1, c)
              || spell(board, word, k + 1, r, c - 1)
              || spell(board, word, k + 1, r - 1, c);
    //@ undo
    board[r][c] = word[k];
    return found;
//@ -
}

bool exists(vector<string>& board, string word) {
    //@ rare
    auto often = [&](char letter) {
        int times = 0;
        for (const string& row : board) times += count(row.begin(), row.end(), letter);
        return times;
    };
    if (often(word[0]) > often(word.back())) reverse(word.begin(), word.end());
    //@ start
    for (int r = 0; r < (int)board.size(); r++) {
        for (int c = 0; c < (int)board[0].size(); c++) {
            if (spell(board, word, 0, r, c)) return true;
        }
    }
    //@ nowhere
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
    string word;
    cin >> word;
    cout << (exists(board, word) ? "true" : "false") << "\n";
//@ -
}
