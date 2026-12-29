#include <algorithm>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

vector<vector<int>> levels(const Node* root) {
    //@ start
    vector<vector<int>> lines;
    queue<const Node*> waiting;
    waiting.push(root);
    //@ level
    while (!waiting.empty()) {
        vector<int> line;
        for (int left = waiting.size(); left > 0; left--) {
            //@ take
            const Node* node = waiting.front();
            waiting.pop();
            line.push_back(node->val);
            if (node->left) waiting.push(node->left);
            if (node->right) waiting.push(node->right);
        //@ -
        }
        //@ write
        if (lines.size() % 2 == 1) reverse(line.begin(), line.end());
        lines.push_back(line);
    //@ -
    }
    //@ done
    return lines;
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
    for (const vector<int>& line : levels(readTree())) {
        for (size_t i = 0; i < line.size(); i++) cout << (i > 0 ? " " : "") << line[i];
        cout << "\n";
    }
//@ -
}
