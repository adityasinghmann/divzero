#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> run(const vector<pair<string, int>>& ops) {
    //@ start
    vector<pair<int, int>> stack;  // value, smallest so far
    vector<int> out;
    for (const auto& [op, x] : ops) {
        //@ push
        if (op == "push") {
            int smallest = stack.empty() ? x : min(x, stack.back().second);
            stack.push_back({x, smallest});
        //@ pop
        } else if (op == "pop") {
            stack.pop_back();
        //@ top
        } else if (op == "top") {
            out.push_back(stack.back().first);
        //@ min
        } else {
            out.push_back(stack.back().second);
        }
    //@ -
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<pair<string, int>> ops(n);
    for (auto& [op, x] : ops) {
        cin >> op;
        if (op == "push") cin >> x;
    }
    for (int x : run(ops)) cout << x << "\n";
//@ -
}
