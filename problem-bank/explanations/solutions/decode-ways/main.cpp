#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

long long decodings(const string& digits) {
    //@ start
    int n = digits.size();
    vector<long long> ways(n + 1);
    ways[0] = 1;
    //@ loop
    for (int i = 1; i <= n; i++) {
        //@ one
        if (digits[i - 1] != '0') {
            ways[i] += ways[i - 1];
        }
        //@ two
        if (i >= 2) {
            int pair = (digits[i - 2] - '0') * 10 + (digits[i - 1] - '0');
            if (10 <= pair && pair <= 26) {
                ways[i] += ways[i - 2];
            }
        }
    //@ -
    }
    //@ done
    return ways[n];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string digits;
    cin >> digits;
    cout << decodings(digits) << "\n";
//@ -
}
