#include <algorithm>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

//@ find
int find(vector<int>& parent, int x) {
    while (parent[x] != x) {
        parent[x] = parent[parent[x]];
        x = parent[x];
    }
    return x;
}
//@ -

vector<string> mergeAccounts(const vector<vector<string>>& accounts) {
    //@ start
    int n = accounts.size();
    vector<int> parent(n);
    for (int i = 0; i < n; i++) parent[i] = i;
    unordered_map<string, int> owner;
    //@ each
    for (int i = 0; i < n; i++) {
        for (size_t k = 1; k < accounts[i].size(); k++) {
            const string& handle = accounts[i][k];
            //@ join
            int first = owner.emplace(handle, i).first->second;
            parent[find(parent, i)] = find(parent, first);
        //@ -
        }
    }
    //@ collect
    map<int, set<string>> groups;
    for (int i = 0; i < n; i++) {
        groups[find(parent, i)].insert(accounts[i].begin() + 1, accounts[i].end());
    }
    //@ write
    vector<string> lines;
    for (auto& [root, handles] : groups) {
        string line = accounts[root][0];
        for (const string& handle : handles) line += " " + handle;
        lines.push_back(line);
    }
    sort(lines.begin(), lines.end());
    return lines;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n >> ws;
    vector<vector<string>> accounts(n);
    for (auto& account : accounts) {
        string line, word;
        getline(cin, line);
        istringstream words(line);
        while (words >> word) account.push_back(word);
    }
    for (const string& line : mergeAccounts(accounts)) cout << line << "\n";
//@ -
}
