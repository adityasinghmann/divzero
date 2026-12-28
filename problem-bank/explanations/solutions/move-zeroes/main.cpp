#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void moveZeroes(vector<int>& nums) {
    //@ init
    int write = 0;
    //@ scan
    for (int read = 0; read < (int)nums.size(); read++) {
        //@ keep
        if (nums[read] != 0) {
            swap(nums[write], nums[read]);
            write++;
        }
    //@ -
    }
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    moveZeroes(nums);
    //@ output
    for (int i = 0; i < n; i++) cout << (i ? " " : "") << nums[i];
    cout << "\n";
//@ -
}
