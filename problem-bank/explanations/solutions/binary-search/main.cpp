#include <iostream>
#include <vector>
using namespace std;

int search(const vector<int>& nums, int target) {
    //@ start
    int lo = 0, hi = (int)nums.size() - 1;
    while (lo <= hi) {
        //@ middle
        int mid = (lo + hi) / 2;
        if (nums[mid] == target) return mid;
        //@ cut
        if (nums[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    //@ -
    }
    //@ done
    return -1;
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
    cout << search(nums, target) << "\n";
//@ -
}
