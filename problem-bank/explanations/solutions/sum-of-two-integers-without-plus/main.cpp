#include <iostream>
using namespace std;

int add(unsigned a, unsigned b) {
    while (b != 0) {
        //@ carry
        unsigned carry = (a & b) << 1;
        //@ add
        a = a ^ b;
        b = carry;
    //@ -
    }
    //@ done
    return (int)a;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int a, b;
    cin >> a >> b;
    cout << add(a, b) << "\n";
//@ -
}
