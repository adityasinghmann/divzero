#include <iostream>
#include <string>
#include <vector>
using namespace std;

void extend(int n, int opened, int closed, const string& text, vector<string>& out) {
    //@ full
    if ((int)text.size() == 2 * n) {
        out.push_back(text);
        return;
    }
    //@ open
    if (opened < n) extend(n, opened + 1, closed, text + "(", out);
    //@ close
    if (closed < opened) extend(n, opened, closed + 1, text + ")", out);
//@ -
}

vector<string> parentheses(int n) {
    //@ start
    vector<string> out;
    extend(n, 0, 0, "", out);
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (const string& word : parentheses(n)) cout << word << "\n";
//@ -
}
