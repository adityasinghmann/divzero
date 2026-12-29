#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool isPalindrome(const string& piece) {
    //@ mirror
    return equal(piece.begin(), piece.end(), piece.rbegin());
//@ -
}

void extend(const string& s, int start, vector<string>& chosen, vector<string>& out) {
    //@ full
    if (start == (int)s.size()) {
        string line;
        for (const string& piece : chosen) line += (line.empty() ? "" : " ") + piece;
        out.push_back(line);
        return;
    }
    //@ loop
    for (int end = start + 1; end <= (int)s.size(); end++) {
        //@ check
        string piece = s.substr(start, end - start);
        if (!isPalindrome(piece)) continue;
        //@ choose
        chosen.push_back(piece);
        //@ deeper
        extend(s, end, chosen, out);
        //@ undo
        chosen.pop_back();
    //@ -
    }
}

vector<string> partitions(const string& s) {
    //@ start
    vector<string> chosen, out;
    extend(s, 0, chosen, out);
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    for (const string& line : partitions(s)) cout << line << "\n";
//@ -
}
