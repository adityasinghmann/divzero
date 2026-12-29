#include <iostream>
#include <string>
#include <utility>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

void invert(Node* node) {
    //@ empty
    if (!node) return;
    //@ swap
    swap(node->left, node->right);
    //@ below
    invert(node->left);
    invert(node->right);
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
    invert(root);
    printTree(root);
//@ -
}
