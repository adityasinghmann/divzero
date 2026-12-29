#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

int partsNeeded(const vector<int>& nums, long long limit) {
    //@ fill
    int parts = 1;
    long long sum = 0;
    for (int x : nums) {
        if (sum + x > limit) {
            parts++;
            sum = 0;
        }
        sum += x;
    }
    return parts;
//@ -
}

long long smallestLimit(const vector<int>& nums, int k) {
    //@ start
    long long lo = *max_element(nums.begin(), nums.end());
    long long hi = accumulate(nums.begin(), nums.end(), 0LL);
    while (lo < hi) {
        //@ middle
        long long mid = (lo + hi) / 2;
        int parts = partsNeeded(nums, mid);
        //@ cut
        if (parts <= k) hi = mid;
        else lo = mid + 1;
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
    int k;
    cin >> k;
    cout << smallestLimit(nums, k) << "\n";
//@ -
}
