#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

Node* erase(Node* node, int key) {
    //@ missing
    if (!node) return nullptr;
    //@ search
    if (key < node->val) {
        node->left = erase(node->left, key);
    } else if (key > node->val) {
        node->right = erase(node->right, key);
    //@ simple
    } else if (!node->left || !node->right) {
        return node->left ? node->left : node->right;
    //@ successor
    } else {
        Node* next = node->right;
        while (next->left) next = next->left;
        node->val = next->val;
        //@ again
        node->right = erase(node->right, next->val);
    }
    //@ up
    return node;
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

//@ io
void printTree(Node* root) {
    vector<Node*> row = {root};
    string line, nulls;
    for (size_t i = 0; i < row.size(); i++) {
        if (!row[i]) {
            nulls += "null ";
            continue;
        }
        line += nulls + to_string(row[i]->val) + " ";
        nulls = "";
        row.push_back(row[i]->left);
        row.push_back(row[i]->right);
    }
    cout << (root ? line : "EMPTY") << "\n";
}
//@ -

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Node* root = readTree();
    int key;
    cin >> key;
    printTree(erase(root, key));
//@ -
}
