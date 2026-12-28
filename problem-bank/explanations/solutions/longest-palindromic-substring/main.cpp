#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

string longestPalindrome(const string& s) {
    //@ start
    int n = s.size();
    int bestStart = 0, bestLength = 0;
    //@ centre
    for (int centre = 0; centre < 2 * n - 1; centre++) {
        int left = centre / 2;
        int right = left + centre % 2;
        //@ grow
        while (left >= 0 && right < n && s[left] == s[right]) {
            left--;
            right++;
        }
        //@ keep
        int length = right - left - 1;
        if (length > bestLength) {
            bestLength = length;
            bestStart = left + 1;
        }
    //@ -
    }
    //@ done
    return s.substr(bestStart, bestLength);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cout << longestPalindrome(s) << "\n";
//@ -
}
