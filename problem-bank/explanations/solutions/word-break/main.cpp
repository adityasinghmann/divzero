#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool canCut(const string& s, const vector<string>& dictionary) {
    //@ start
    int n = s.size();
    vector<bool> can(n + 1, false);
    can[0] = true;
    //@ loop
    for (int i = 1; i <= n; i++) {
        //@ word
        for (const string& word : dictionary) {
            int start = i - (int)word.size();
            //@ check
            if (start >= 0 && can[start]
                    && s.compare(start, word.size(), word) == 0) {
                can[i] = true;
                break;
            }
        //@ -
        }
    }
    //@ done
    return can[n];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    int count;
    cin >> s >> count;
    vector<string> dictionary(count);
    for (string& word : dictionary) cin >> word;
    cout << (canCut(s, dictionary) ? "true" : "false") << "\n";
//@ -
}
