#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

int depth(const Node* node, int& best) {
    //@ empty
    if (!node) return 0;
    //@ below
    int left = depth(node->left, best);
    int right = depth(node->right, best);
    //@ bend
    best = max(best, left + right);
    //@ up
    return 1 + max(left, right);
//@ -
}

int diameter(const Node* root) {
    //@ start
    int best = 0;
    //@ done
    depth(root, best);
    return best;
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
    cout << diameter(readTree()) << "\n";
//@ -
}
