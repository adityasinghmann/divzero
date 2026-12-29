#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void nextPermutation(vector<int>& nums) {
    //@ dip
    int i = nums.size() - 2;
    while (i >= 0 && nums[i] >= nums[i + 1]) i--;
    //@ partner
    if (i >= 0) {
        int j = nums.size() - 1;
        while (nums[j] <= nums[i]) j--;
        //@ swap
        swap(nums[i], nums[j]);
    }
    //@ tail
    reverse(nums.begin() + i + 1, nums.end());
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
    nextPermutation(nums);
    for (int x : nums) cout << x << " ";
    cout << "\n";
//@ -
}
