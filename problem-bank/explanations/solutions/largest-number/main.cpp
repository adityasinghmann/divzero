#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

bool before(const string& a, const string& b) {
    //@ compare
    return a + b > b + a;
//@ -
}

string largest(vector<string>& words) {
    //@ sort
    sort(words.begin(), words.end(), before);
    //@ zero
    if (words[0] == "0") return "0";
    //@ join
    string out;
    for (const string& word : words) out += word;
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<string> words(n);
    for (string& word : words) cin >> word;
    cout << largest(words) << "\n";
//@ -
}
