#include <iostream>
#include <vector>
using namespace std;

int duplicate(const vector<int>& nums) {
    //@ start
    int slow = 0, fast = 0;
    while (true) {
        //@ run
        slow = nums[slow];
        fast = nums[nums[fast]];
        //@ meet
        if (slow == fast) break;
    //@ -
    }
    //@ again
    int finder = 0;
    while (finder != slow) {
        //@ walk
        finder = nums[finder];
        slow = nums[slow];
    //@ -
    }
    //@ found
    return finder;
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
    cout << duplicate(nums) << "\n";
//@ -
}
