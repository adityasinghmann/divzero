#include <iostream>
#include <utility>
#include <vector>
using namespace std;

pair<int, int> twoSum(const vector<int>& nums, int target) {
    //@ init
    int left = 0, right = (int)nums.size() - 1;
    //@ loop
    while (left < right) {
        //@ sum
        long long sum = (long long)nums[left] + nums[right];
        //@ found
        if (sum == target) {
            return {left + 1, right + 1};
        //@ need-more
        } else if (sum < target) {
            left++;
        //@ need-less
        } else {
            right--;
        }
    //@ -
    }
    //@ no-pair
    return {-1, -1};
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, target;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    cin >> target;
    auto [i, j] = twoSum(nums, target);
    cout << i << " " << j << "\n";
//@ -
}
