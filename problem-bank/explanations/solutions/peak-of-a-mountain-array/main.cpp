#include <iostream>
#include <vector>
using namespace std;

int peak(const vector<int>& nums) {
    //@ start
    int lo = 0, hi = (int)nums.size() - 1;
    while (lo < hi) {
        //@ middle
        int mid = (lo + hi) / 2;
        //@ cut
        if (nums[mid] < nums[mid + 1]) lo = mid + 1;
        else hi = mid;
    //@ -
    }
    //@ done
    return lo;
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
    cout << peak(nums) << "\n";
//@ -
}
