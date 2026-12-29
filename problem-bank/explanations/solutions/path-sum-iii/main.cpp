#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

unordered_map<long long, int> seen;

int count(const Node* node, long long sum, int target) {
    //@ empty
    if (!node) return 0;
    //@ look
    sum += node->val;
    auto found = seen.find(sum - target);
    int total = found == seen.end() ? 0 : found->second;
    //@ enter
    seen[sum]++;
    //@ below
    total += count(node->left, sum, target);
    total += count(node->right, sum, target);
    //@ leave
    seen[sum]--;
    return total;
//@ -
}

int paths(const Node* root, int target) {
    //@ start
    seen[0] = 1;
    //@ done
    return count(root, 0, target);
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
    int target;
    cin >> target;
    cout << paths(root, target) << "\n";
//@ -
}
