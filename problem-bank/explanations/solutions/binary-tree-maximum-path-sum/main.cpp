#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

long long gain(const Node* node, long long& best) {
    //@ empty
    if (!node) return 0;
    //@ below
    long long left = max(0LL, gain(node->left, best));
    long long right = max(0LL, gain(node->right, best));
    //@ bend
    best = max(best, node->val + left + right);
    //@ up
    return node->val + max(left, right);
//@ -
}

long long maxPathSum(const Node* root) {
    //@ start
    long long best = root->val;
    //@ done
    gain(root, best);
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
    cout << maxPathSum(readTree()) << "\n";
//@ -
}
