#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int maxSubarray(const vector<int>& nums) {
    //@ start
    int here = nums[0], best = nums[0];
    for (size_t i = 1; i < nums.size(); i++) {
        //@ choose
        here = max(nums[i], here + nums[i]);
        //@ best
        best = max(best, here);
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
    cout << maxSubarray(nums) << "\n";
//@ -
}
