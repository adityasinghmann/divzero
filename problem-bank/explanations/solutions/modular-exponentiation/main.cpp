#include <iostream>
using namespace std;

long long power(long long base, long long exp, long long mod) {
    //@ start
    long long result = 1 % mod;
    base %= mod;
    while (exp > 0) {
        //@ use
        if (exp % 2 == 1) result = result * base % mod;
        //@ square
        base = base * base % mod;
        exp /= 2;
    //@ -
    }
    //@ done
    return result;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long base, exp, mod;
    cin >> base >> exp >> mod;
    cout << power(base, exp, mod) << "\n";
//@ -
}
