#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long largestSum(const vector<int>& nums, int k) {
    //@ first
    long long sum = 0;
    for (int i = 0; i < k; i++) sum += nums[i];
    long long best = sum;
    for (int i = k; i < (int)nums.size(); i++) {
        //@ slide
        sum += nums[i] - nums[i - k];
        //@ record
        best = max(best, sum);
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
    int k;
    cin >> k;
    cout << largestSum(nums, k) << "\n";
//@ -
}
