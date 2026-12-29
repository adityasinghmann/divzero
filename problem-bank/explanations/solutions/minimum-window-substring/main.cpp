#include <iostream>
#include <string>
#include <unordered_map>
using namespace std;

string shortest(const string& s, const string& t) {
    //@ start
    unordered_map<char, int> need;
    for (char c : t) need[c]++;
    int missing = t.size();
    int left = 0, from = 0, best = s.size() + 1;
    for (int right = 0; right < (int)s.size(); right++) {
        //@ enter
        if (need[s[right]] > 0) missing--;
        need[s[right]]--;
        while (missing == 0) {
            //@ record
            if (right - left + 1 < best) {
                best = right - left + 1;
                from = left;
            }
            //@ shrink
            need[s[left]]++;
            if (need[s[left]] > 0) missing++;
            left++;
        //@ -
        }
    }
    //@ done
    return best > (int)s.size() ? "-1" : s.substr(from, best);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s, t;
    cin >> s >> t;
    cout << shortest(s, t) << "\n";
//@ -
}
