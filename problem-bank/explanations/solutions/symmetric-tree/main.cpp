#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

bool mirror(const Node* a, const Node* b) {
    //@ missing
    if (!a || !b) return a == b;
    //@ values
    if (a->val != b->val) return false;
    //@ below
    return mirror(a->left, b->right) && mirror(a->right, b->left);
//@ -
}

bool symmetric(const Node* root) {
    //@ done
    return mirror(root->left, root->right);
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
    cout << (symmetric(readTree()) ? "true" : "false") << "\n";
//@ -
}
