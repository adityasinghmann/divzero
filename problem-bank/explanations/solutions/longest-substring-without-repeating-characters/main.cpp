#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_map>
using namespace std;

int longest(const string& s) {
    //@ start
    unordered_map<char, int> last;
    int left = 0, best = 0;
    for (int right = 0; right < (int)s.size(); right++) {
        //@ jump
        auto seen = last.find(s[right]);
        if (seen != last.end() && seen->second >= left) left = seen->second + 1;
        //@ enter
        last[s[right]] = right;
        best = max(best, right - left + 1);
    //@ -
    }
    //@ done
    return best;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << longest(s) << "\n";
//@ -
}
