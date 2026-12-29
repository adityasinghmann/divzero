#include <climits>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

bool valid(const Node* node, long long low, long long high) {
    //@ empty
    if (!node) return true;
    //@ range
    if (node->val <= low || node->val >= high) return false;
    //@ below
    return valid(node->left, low, node->val) && valid(node->right, node->val, high);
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
    cout << (valid(readTree(), LLONG_MIN, LLONG_MAX) ? "true" : "false") << "\n";
//@ -
}
