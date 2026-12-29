#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long atMost(const vector<int>& nums, int k) {
    //@ start
    vector<int> count(nums.size() + 1);
    int left = 0, different = 0;
    long long pieces = 0;
    for (int right = 0; right < (int)nums.size(); right++) {
        //@ enter
        if (count[nums[right]]++ == 0) different++;
        while (different > k) {
            //@ shrink
            if (--count[nums[left]] == 0) different--;
            left++;
        //@ -
        }
        //@ add
        pieces += right - left + 1;
    //@ -
    }
    //@ total
    return pieces;
//@ -
}

long long exactly(const vector<int>& nums, int k) {
    //@ both
    long long most = atMost(nums, k);
    long long fewer = atMost(nums, k - 1);
    //@ subtract
    return most - fewer;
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
    cout << exactly(nums, k) << "\n";
//@ -
}
