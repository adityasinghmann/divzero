#include <cctype>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

string decode(const string& s) {
    //@ start
    vector<pair<string, int>> stack;
    string text;
    int times = 0;
    for (char c : s) {
        //@ digit
        if (isdigit(c)) {
            times = times * 10 + (c - '0');
        //@ open
        } else if (c == '[') {
            stack.push_back({text, times});
            text = "";
            times = 0;
        //@ close
        } else if (c == ']') {
            auto [before, count] = stack.back();
            stack.pop_back();
            for (int i = 0; i < count; i++) before += text;
            text = before;
        //@ letter
        } else {
            text += c;
        }
    //@ -
    }
    //@ done
    return text;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << decode(s) << "\n";
//@ -
}
