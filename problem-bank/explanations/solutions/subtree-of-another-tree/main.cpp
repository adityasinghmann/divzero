#include <array>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

map<array<int, 3>, int> numbers;

int number(const Node* node) {
    //@ empty
    if (!node) return 0;
    //@ below
    int left = number(node->left);
    int right = number(node->right);
    //@ give
    array<int, 3> kind = {node->val, left, right};
    return numbers.emplace(kind, numbers.size() + 1).first->second;
//@ -
}

bool isSubtree(const Node* root, const Node* sub) {
    //@ root
    number(root);
    //@ sub
    size_t known = numbers.size();
    number(sub);
    return numbers.size() == known;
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
    cout << (isSubtree(root, readTree()) ? "true" : "false") << "\n";
//@ -
}
