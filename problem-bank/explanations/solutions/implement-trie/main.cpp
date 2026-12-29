#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<bool> run(const vector<pair<string, string>>& ops) {
    //@ start
    // Node 0 is the root. A node knows its first child and its next sibling.
    vector<int> first = {0}, sibling = {0};
    vector<char> letter = {' '}, isWord = {false};
    vector<bool> out;
    for (auto& [op, word] : ops) {
        int node = 0;
        for (char c : word) {
            //@ look
            int child = first[node];
            while (child && letter[child] != c) child = sibling[child];
            //@ missing
            if (!child && op != "insert") {
                node = -1;
                break;
            }
            //@ grow
            if (!child) {
                child = first.size();
                first.push_back(0);
                sibling.push_back(first[node]);
                letter.push_back(c);
                isWord.push_back(false);
                first[node] = child;
            }
            //@ step
            node = child;
        //@ -
        }
        //@ insert
        if (op == "insert") isWord[node] = true;
        //@ search
        else if (op == "search") out.push_back(node > 0 && isWord[node]);
        //@ prefix
        else out.push_back(node > 0);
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
    vector<pair<string, string>> ops(n);
    for (auto& [op, word] : ops) cin >> op >> word;
    for (bool answer : run(ops)) cout << (answer ? "true" : "false") << "\n";
//@ -
}
