#include <iostream>
#include <map>
#include <queue>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

vector<vector<int>> columns(const Node* root) {
    //@ start
    map<int, vector<int>> lines;
    queue<pair<const Node*, int>> waiting;
    waiting.push({root, 0});
    //@ take
    while (!waiting.empty()) {
        auto [node, column] = waiting.front();
        waiting.pop();
        lines[column].push_back(node->val);
        if (node->left) waiting.push({node->left, column - 1});
        if (node->right) waiting.push({node->right, column + 1});
    }
    //@ done
    vector<vector<int>> sorted;
    for (const auto& [column, line] : lines) sorted.push_back(line);
    return sorted;
//@ -
}

//@ io
Node* readTree() {
    int n;
    cin >> n;
    vector<Node*> parents;
    for (int i = 0; i < n; i++) {
        string token;
        cin >> token;
        Node* node = token == "null" ? nullptr : new Node{stoi(token)};
        if (i > 0) {
            Node* parent = parents[(i - 1) / 2];
            (i % 2 == 1 ? parent->left : parent->right) = node;
        }
        if (node) parents.push_back(node);
    }
    return parents[0];
}
//@ -

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for (const vector<int>& line : columns(readTree())) {
        for (size_t i = 0; i < line.size(); i++) cout << (i > 0 ? " " : "") << line[i];
        cout << "\n";
    }
//@ -
}
