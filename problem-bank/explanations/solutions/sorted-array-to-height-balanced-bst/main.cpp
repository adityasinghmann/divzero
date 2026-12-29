#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Node {
    int val;
    Node *left = nullptr, *right = nullptr;
};

Node* build(const vector<int>& nums, int low, int high) {
    //@ empty
    if (low > high) return nullptr;
    //@ middle
    int middle = (low + high) / 2;
    Node* node = new Node{nums[middle]};
    //@ below
    node->left = build(nums, low, middle - 1);
    node->right = build(nums, middle + 1, high);
    //@ up
    return node;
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
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    printTree(build(nums, 0, n - 1));
//@ -
}
