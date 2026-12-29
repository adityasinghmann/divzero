#include <iostream>
#include <vector>
using namespace std;

int firstAtLeast(const vector<int>& nums, int x) {
    //@ start
    int lo = 0, hi = nums.size();
    while (lo < hi) {
        //@ middle
        int mid = (lo + hi) / 2;
        if (nums[mid] < x) lo = mid + 1;
        else hi = mid;
    //@ -
    }
    //@ border
    return lo;
//@ -
}

pair<int, int> positions(const vector<int>& nums, int target) {
    //@ first
    int first = firstAtLeast(nums, target);
    //@ missing
    if (first == (int)nums.size() || nums[first] != target) return {-1, -1};
    //@ last
    int last = firstAtLeast(nums, target + 1) - 1;
    return {first, last};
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
    int target;
    cin >> target;
    auto [first, last] = positions(nums, target);
    cout << first << " " << last << "\n";
//@ -
}
