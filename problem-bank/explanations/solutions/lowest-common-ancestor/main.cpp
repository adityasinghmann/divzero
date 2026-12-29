#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

const Node* find(const Node* node, int p, int q) {
    //@ stop
    if (!node || node->val == p || node->val == q) return node;
    //@ below
    const Node* left = find(node->left, p, q);
    const Node* right = find(node->right, p, q);
    //@ both
    if (left && right) return node;
    //@ up
    return left ? left : right;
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
    Node* root = readTree();
    int p, q;
    cin >> p >> q;
    cout << find(root, p, q)->val << "\n";
//@ -
}
