#include <iostream>
#include <vector>
using namespace std;

vector<long long> productExceptSelf(const vector<int>& nums) {
    //@ start
    int n = nums.size();
    vector<long long> out(n);
    long long before = 1, after = 1;
    //@ left
    for (int i = 0; i < n; i++) {
        out[i] = before;
        before *= nums[i];
    }
    //@ right
    for (int i = n - 1; i >= 0; i--) {
        out[i] *= after;
        after *= nums[i];
    }
    //@ done
    return out;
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
    for (long long x : productExceptSelf(nums)) cout << x << " ";
    cout << "\n";
//@ -
}
