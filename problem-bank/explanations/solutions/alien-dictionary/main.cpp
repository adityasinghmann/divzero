#include <functional>
#include <iostream>
#include <map>
#include <queue>
#include <set>
#include <string>
#include <vector>
using namespace std;

string alphabet(const vector<string>& words) {
    //@ letters
    map<char, set<char>> after;
    map<char, int> missing;
    for (const string& word : words) {
        for (char c : word) missing[c] = 0;
    }
    //@ compare
    for (size_t w = 1; w < words.size(); w++) {
        const string &a = words[w - 1], &b = words[w];
        size_t i = 0;
        while (i < a.size() && i < b.size() && a[i] == b[i]) i++;
        if (i == b.size() && a.size() > b.size()) return "INVALID";
        if (i < a.size() && i < b.size() && after[a[i]].insert(b[i]).second) {
            missing[b[i]]++;
        }
    }
    //@ ready
    priority_queue<char, vector<char>, greater<char>> ready;
    for (auto [letter, count] : missing) {
        if (count == 0) ready.push(letter);
    }
    string order;
    //@ take
    while (!ready.empty()) {
        char letter = ready.top();
        ready.pop();
        order += letter;
        //@ open
        for (char later : after[letter]) {
            missing[later]--;
            if (missing[later] == 0) ready.push(later);
        }
    //@ -
    }
    //@ done
    return order.size() == missing.size() ? order : "INVALID";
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
    cout << alphabet(words) << "\n";
//@ -
}
