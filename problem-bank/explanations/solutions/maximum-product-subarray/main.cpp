#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int maxProduct(const vector<int>& nums) {
    //@ start
    int n = nums.size();
    vector<int> high(n), low(n);
    high[0] = low[0] = nums[0];
    int best = nums[0];
    //@ loop
    for (int i = 1; i < n; i++) {
        //@ extend
        int x = nums[i];
        int a = high[i - 1] * x;
        int b = low[i - 1] * x;
        //@ keep
        high[i] = max({x, a, b});
        low[i] = min({x, a, b});
        best = max(best, high[i]);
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
    int n;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    cout << maxProduct(nums) << "\n";
//@ -
}
