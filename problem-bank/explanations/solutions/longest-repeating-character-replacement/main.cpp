#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int longest(const string& s, int k) {
    //@ start
    vector<int> count(26);
    int left = 0, best = 0;
    for (int right = 0; right < (int)s.size(); right++) {
        //@ enter
        count[s[right] - 'A']++;
        while (right - left + 1 - *max_element(count.begin(), count.end()) > k) {
            //@ shrink
            count[s[left] - 'A']--;
            left++;
        //@ -
        }
        //@ record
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
    int k;
    cin >> s >> k;
    cout << longest(s, k) << "\n";
//@ -
}
