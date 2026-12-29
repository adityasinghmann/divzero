#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int firstMissing(vector<int>& nums) {
    //@ place
    int n = nums.size();
    for (int i = 0; i < n; i++) {
        while (nums[i] >= 1 && nums[i] <= n && nums[nums[i] - 1] != nums[i]) {
            //@ swap
            swap(nums[nums[i] - 1], nums[i]);
        //@ -
        }
    }
    //@ search
    for (int i = 0; i < n; i++) {
        if (nums[i] != i + 1) return i + 1;
    }
    //@ full
    return n + 1;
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
    cout << firstMissing(nums) << "\n";
//@ -
}
