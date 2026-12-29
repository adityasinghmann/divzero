#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

vector<int> rightSide(const Node* root) {
    //@ start
    vector<int> seen;
    queue<const Node*> waiting;
    waiting.push(root);
    //@ level
    while (!waiting.empty()) {
        const Node* node = nullptr;
        for (int left = waiting.size(); left > 0; left--) {
            //@ take
            node = waiting.front();
            waiting.pop();
            if (node->left) waiting.push(node->left);
            if (node->right) waiting.push(node->right);
        //@ -
        }
        //@ write
        seen.push_back(node->val);
    //@ -
    }
    //@ done
    return seen;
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
    for (int value : rightSide(readTree())) cout << value << " ";
    cout << "\n";
//@ -
}
