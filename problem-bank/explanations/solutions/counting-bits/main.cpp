#include <iostream>
#include <vector>
using namespace std;

vector<int> countBits(int n) {
    //@ start
    vector<int> ones(n + 1);
    //@ count
    for (int i = 1; i <= n; i++) ones[i] = ones[i / 2] + i % 2;
    //@ done
    return ones;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int x : countBits(n)) cout << x << " ";
    cout << "\n";
//@ -
}
