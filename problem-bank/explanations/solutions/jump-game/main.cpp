#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

bool canReach(const vector<int>& nums) {
    //@ start
    int far = 0;
    for (int i = 0; i < (int)nums.size(); i++) {
        //@ stuck
        if (i > far) return false;
        //@ reach
        far = max(far, i + nums[i]);
    //@ -
    }
    //@ done
    return true;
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
    cout << (canReach(nums) ? "true" : "false") << "\n";
//@ -
}
