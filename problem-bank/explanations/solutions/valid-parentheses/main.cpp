#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

bool isValid(const string& s) {
    //@ start
    unordered_map<char, char> partner = {{'(', ')'}, {'[', ']'}, {'{', '}'}};
    vector<char> waiting;
    for (char c : s) {
        //@ open
        if (partner.count(c)) {
            waiting.push_back(partner[c]);
        //@ close
        } else {
            if (waiting.empty() || waiting.back() != c) return false;
            waiting.pop_back();
        }
    //@ -
    }
    //@ done
    return waiting.empty();
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << (isValid(s) ? "true" : "false") << "\n";
//@ -
}
