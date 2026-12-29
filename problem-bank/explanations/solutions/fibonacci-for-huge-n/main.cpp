#include <array>
#include <iostream>
using namespace std;

const long long MOD = 1000000007;
using Matrix = array<array<long long, 2>, 2>;

Matrix times(const Matrix& a, const Matrix& b) {
    //@ times
    Matrix out{};
    for (int r = 0; r < 2; r++) {
        for (int c = 0; c < 2; c++) {
            out[r][c] = (a[r][0] * b[0][c] + a[r][1] * b[1][c]) % MOD;
        }
    }
    return out;
//@ -
}

long long fibonacci(long long n) {
    //@ start
    Matrix result = {{{1, 0}, {0, 1}}};
    Matrix step = {{{1, 1}, {1, 0}}};
    while (n > 0) {
        //@ use
        if (n % 2 == 1) result = times(result, step);
        //@ square
        step = times(step, step);
        n /= 2;
    //@ -
    }
    //@ done
    return result[0][1];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n;
    cin >> n;
    cout << fibonacci(n) << "\n";
//@ -
}
