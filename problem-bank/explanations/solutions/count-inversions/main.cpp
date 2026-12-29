#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long sortAndCount(vector<int>& nums, int low, int high) {
    //@ small
    if (high - low < 2) return 0;
    //@ halves
    int mid = (low + high) / 2;
    long long count = sortAndCount(nums, low, mid) + sortAndCount(nums, mid, high);
    //@ merge
    vector<int> merged;
    int i = low, j = mid;
    while (i < mid || j < high) {
        //@ left
        if (j == high || (i < mid && nums[i] <= nums[j])) {
            merged.push_back(nums[i++]);
        //@ right
        } else {
            merged.push_back(nums[j++]);
            count += mid - i;
        }
    //@ -
    }
    //@ back
    copy(merged.begin(), merged.end(), nums.begin() + low);
    return count;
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
    cout << sortAndCount(nums, 0, n) << "\n";
//@ -
}
