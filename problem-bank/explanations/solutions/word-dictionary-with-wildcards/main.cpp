#include <algorithm>
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<bool> run(const vector<pair<string, string>>& ops) {
    //@ start
    vector<array<int, 26>> children(1);  // node 0 is the root
    vector<char> isWord(1);
    vector<bool> out;
    for (auto& [op, word] : ops) {
        if (op == "add") {
            //@ add
            int node = 0;
            for (char c : word) {
                if (!children[node][c - 'a']) {
                    children[node][c - 'a'] = children.size();
                    children.push_back({});
                    isWord.push_back(false);
                }
                node = children[node][c - 'a'];
            }
            //@ end
            isWord[node] = true;
        //@ -
        } else {
            //@ begin
            vector<int> here = {0};
            for (char c : word) {
                vector<int> below;
                for (int node : here) {
                    //@ dot
                    if (c == '.') {
                        for (int child : children[node]) {
                            if (child) below.push_back(child);
                        }
                    //@ letter
                    } else {
                        int child = children[node][c - 'a'];
                        if (child) below.push_back(child);
                    }
                //@ begin
                }
                here.swap(below);
            }
            //@ answer
            out.push_back(any_of(here.begin(), here.end(),
                                 [&](int node) { return isWord[node]; }));
        //@ -
        }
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
