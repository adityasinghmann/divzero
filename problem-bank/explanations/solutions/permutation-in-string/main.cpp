#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool containsPermutation(const string& pattern, const string& text) {
    //@ start
    vector<int> need(26), have(26);
    for (char c : pattern) need[c - 'a']++;
    int size = pattern.size();
    for (int i = 0; i < (int)text.size(); i++) {
        //@ enter
        have[text[i] - 'a']++;
        //@ leave
        if (i >= size) have[text[i - size] - 'a']--;
        //@ compare
        if (have == need) return true;
    //@ -
    }
    //@ done
    return false;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string pattern, text;
    cin >> pattern >> text;
    cout << (containsPermutation(pattern, text) ? "true" : "false") << "\n";
//@ -
}
