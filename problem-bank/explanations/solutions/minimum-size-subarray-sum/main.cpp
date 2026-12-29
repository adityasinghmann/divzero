#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int shortest(const vector<int>& nums, int target) {
    //@ start
    int left = 0, sum = 0;
    int best = nums.size() + 1;
    for (int right = 0; right < (int)nums.size(); right++) {
        //@ enter
        sum += nums[right];
        while (sum >= target) {
            //@ shrink
            best = min(best, right - left + 1);
            sum -= nums[left];
            left++;
        //@ -
        }
    }
    //@ done
    return best > (int)nums.size() ? 0 : best;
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
    cout << shortest(nums, target) << "\n";
//@ -
}
