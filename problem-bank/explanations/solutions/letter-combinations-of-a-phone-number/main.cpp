#include <iostream>
#include <string>
#include <vector>
using namespace std;

const string KEYS[] = {"",    "",    "abc",  "def", "ghi",
                       "jkl", "mno", "pqrs", "tuv", "wxyz"};

void extend(const string& digits, string& chosen, vector<string>& out) {
    //@ full
    if (chosen.size() == digits.size()) {
        out.push_back(chosen);
        return;
    }
    //@ loop
    for (char letter : KEYS[digits[chosen.size()] - '0']) {
        //@ choose
        chosen.push_back(letter);
        //@ deeper
        extend(digits, chosen, out);
        //@ undo
        chosen.pop_back();
    //@ -
    }
}

vector<string> combinations(const string& digits) {
    //@ start
    vector<string> out;
    string chosen;
    extend(digits, chosen, out);
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string digits;
    cin >> digits;
    for (const string& word : combinations(digits)) cout << word << "\n";
//@ -
}
