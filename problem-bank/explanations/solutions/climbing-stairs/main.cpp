#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

long long climb(int n) {
    //@ start
    vector<long long> ways(n + 1);
    ways[0] = 1;
    ways[1] = 1;
    //@ loop
    for (int i = 2; i <= n; i++) {
        //@ fill
        ways[i] = ways[i - 1] + ways[i - 2];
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
    int n;
    cin >> n;
    cout << climb(n) << "\n";
//@ -
}
