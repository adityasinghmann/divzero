#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int maxCircular(const vector<int>& nums) {
    //@ start
    int high = 0, low = 0, total = 0;
    int best = nums[0], worst = nums[0];
    for (int x : nums) {
        //@ high
        high = max(x, high + x);
        best = max(best, high);
        //@ low
        low = min(x, low + x);
        worst = min(worst, low);
        total += x;
    //@ -
    }
    //@ negative
    if (best < 0) return best;
    //@ done
    return max(best, total - worst);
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
    cout << maxCircular(nums) << "\n";
//@ -
}
