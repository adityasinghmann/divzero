#include <iostream>
#include <vector>
using namespace std;

long long gcd(long long a, long long b) {
    while (b != 0) {
        //@ divide
        long long rest = a % b;
        a = b;
        b = rest;
    //@ -
    }
    //@ found
    return a;
//@ -
}

pair<long long, long long> gcdAndLcm(const vector<int>& nums) {
    //@ start
    long long divisor = nums[0], multiple = nums[0];
    for (int x : nums) {
        //@ divisor
        divisor = gcd(divisor, x);
        //@ multiple
        multiple = multiple / gcd(multiple, x) * x;
    //@ -
    }
    //@ done
    return {divisor, multiple};
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    auto [divisor, multiple] = gcdAndLcm(nums);
    cout << divisor << " " << multiple << "\n";
//@ -
}
