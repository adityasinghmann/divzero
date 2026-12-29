#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

int depth(const Node* node) {
    //@ empty
    if (!node) return 0;
    //@ below
    int left = depth(node->left);
    int right = depth(node->right);
    //@ judge
    if (left == -1 || right == -1 || abs(left - right) > 1) return -1;
    //@ up
    return 1 + max(left, right);
//@ -
}

bool balanced(const Node* root) {
    //@ done
    return depth(root) != -1;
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
    cout << (balanced(readTree()) ? "true" : "false") << "\n";
//@ -
}
