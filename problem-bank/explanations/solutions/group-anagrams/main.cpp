#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

vector<vector<string>> groupAnagrams(const vector<string>& words) {
    //@ start
    unordered_map<string, vector<string>> boxes;
    for (const string& word : words) {
        //@ key
        string key = word;
        sort(key.begin(), key.end());
        //@ add
        boxes[key].push_back(word);
    //@ -
    }
    //@ order
    vector<vector<string>> groups;
    for (auto& [key, group] : boxes) {
        sort(group.begin(), group.end());
        groups.push_back(group);
    }
    sort(groups.begin(), groups.end());
    return groups;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<string> words(n);
    for (string& word : words) cin >> word;
    for (const vector<string>& group : groupAnagrams(words)) {
        string line;
        for (const string& word : group) line += (line.empty() ? "" : " ") + word;
        cout << line << "\n";
    }
//@ -
}
