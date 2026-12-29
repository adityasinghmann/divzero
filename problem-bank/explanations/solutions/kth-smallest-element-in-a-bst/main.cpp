#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

int kthSmallest(const Node* node, int k) {
    //@ start
    vector<const Node*> stack;
    //@ dive
    while (true) {
        while (node) {
            stack.push_back(node);
            node = node->left;
        }
        //@ visit
        node = stack.back();
        stack.pop_back();
        k--;
        if (k == 0) return node->val;
        //@ turn
        node = node->right;
    //@ -
    }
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
    int k;
    cin >> k;
    cout << kthSmallest(root, k) << "\n";
//@ -
}
