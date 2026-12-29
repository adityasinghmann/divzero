#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

struct Node {
    map<char, Node> children;
    string word;  // the word that ends here, if any
};

void walk(vector<string>& board, Node& node, int r, int c, vector<string>& found) {
    //@ fits
    int rows = board.size(), cols = board[0].size();
    if (r < 0 || r >= rows || c < 0 || c >= cols) return;
    char letter = board[r][c];
    auto next = node.children.find(letter);
    if (next == node.children.end()) return;
    //@ word
    Node& child = next->second;
    if (!child.word.empty()) {
        found.push_back(child.word);
        child.word.clear();
    }
    //@ mark
    board[r][c] = '#';
    //@ around
    walk(board, child, r, c + 1, found);
    walk(board, child, r + 1, c, found);
    walk(board, child, r, c - 1, found);
    walk(board, child, r - 1, c, found);
    //@ undo
    board[r][c] = letter;
    //@ prune
    if (child.children.empty()) node.children.erase(next);
//@ -
}

vector<string> spelled(vector<string>& board, const vector<string>& words) {
    //@ build
    Node root;
    for (const string& word : words) {
        Node* node = &root;
        for (char c : word) node = &node->children[c];
        node->word = word;
    }
    //@ start
    vector<string> found;
    for (int r = 0; r < (int)board.size(); r++) {
        for (int c = 0; c < (int)board[0].size(); c++) walk(board, root, r, c, found);
    }
    //@ done
    sort(found.begin(), found.end());
    return found;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols, n;
    cin >> rows >> cols;
    vector<string> board(rows);
    for (string& row : board) cin >> row;
    cin >> n;
    vector<string> words(n);
    for (string& word : words) cin >> word;
    vector<string> found = spelled(board, words);
    for (const string& word : found) cout << word << "\n";
    if (found.empty()) cout << "EMPTY\n";
//@ -
}
