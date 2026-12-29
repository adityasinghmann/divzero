#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int fewestJumps(const vector<int>& nums) {
    //@ start
    int jumps = 0, end = 0, far = 0;
    for (int i = 0; i + 1 < (int)nums.size(); i++) {
        //@ reach
        far = max(far, i + nums[i]);
        //@ jump
        if (i == end) {
            jumps++;
            end = far;
        }
    //@ -
    }
    //@ done
    return jumps;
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
    cout << fewestJumps(nums) << "\n";
//@ -
}
