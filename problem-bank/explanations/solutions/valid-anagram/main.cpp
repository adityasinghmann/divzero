#include <iostream>
#include <string>
using namespace std;

bool anagrams(const string& s, const string& t) {
    //@ length
    if (s.size() != t.size()) return false;
    //@ up
    int count[26] = {};
    for (char c : s) count[c - 'a']++;
    //@ down
    for (char c : t) {
        count[c - 'a']--;
        if (count[c - 'a'] < 0) return false;
    }
    //@ done
    return true;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s, t;
    cin >> s >> t;
    cout << (anagrams(s, t) ? "true" : "false") << "\n";
//@ -
}
