#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

Node* build(const vector<int>& preorder, unordered_map<int, int>& place, int& next,
            int low, int high) {
    //@ empty
    if (low > high) return nullptr;
    //@ root
    Node* node = new Node{preorder[next++]};
    //@ split
    int middle = place[node->val];
    node->left = build(preorder, place, next, low, middle - 1);
    node->right = build(preorder, place, next, middle + 1, high);
    //@ up
    return node;
//@ -
}

Node* rebuild(const vector<int>& preorder, const vector<int>& inorder) {
    //@ start
    unordered_map<int, int> place;
    int n = inorder.size(), next = 0;
    for (int i = 0; i < n; i++) place[inorder[i]] = i;
    //@ done
    return build(preorder, place, next, 0, n - 1);
//@ -
}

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
    int n;
    cin >> n;
    vector<int> preorder(n), inorder(n);
    for (int& value : preorder) cin >> value;
    cin >> n;
    for (int& value : inorder) cin >> value;
    printTree(rebuild(preorder, inorder));
//@ -
}
