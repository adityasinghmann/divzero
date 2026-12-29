#include <iostream>
#include <string>
#include <vector>
using namespace std;

string shortest(const string& s) {
    //@ start
    int n = s.size(), k = 0;
    vector<int> border(n);
    for (int i = 1; i < n; i++) {
        //@ shorter
        while (k > 0 && s[i] != s[k]) k = border[k - 1];
        //@ longer
        if (s[i] == s[k]) k++;
        border[i] = k;
    //@ -
    }
    //@ turn
    string back(s.rbegin(), s.rend());
    k = 0;
    for (char c : back) {
        //@ slide
        while (k > 0 && c != s[k]) k = border[k - 1];
        //@ match
        if (c == s[k]) k++;
    //@ -
    }
    //@ done
    return back.substr(0, n - k) + s;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << shortest(s) << "\n";
//@ -
}
