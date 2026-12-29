#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> occurrences(const string& text, const string& pattern) {
    //@ start
    int m = pattern.size(), k = 0;
    vector<int> border(m), out;
    for (int i = 1; i < m; i++) {
        //@ shorter
        while (k > 0 && pattern[i] != pattern[k]) k = border[k - 1];
        //@ longer
        if (pattern[i] == pattern[k]) k++;
        border[i] = k;
    //@ -
    }
    //@ scan
    k = 0;
    for (int i = 0; i < (int)text.size(); i++) {
        //@ slide
        while (k > 0 && text[i] != pattern[k]) k = border[k - 1];
        //@ match
        if (text[i] == pattern[k]) k++;
        //@ found
        if (k == m) {
            out.push_back(i - m + 1);
            k = border[k - 1];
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
    string text, pattern;
    cin >> text >> pattern;
    vector<int> out = occurrences(text, pattern);
    for (int i : out) cout << i << " ";
    cout << (out.empty() ? "EMPTY\n" : "\n");
//@ -
}
