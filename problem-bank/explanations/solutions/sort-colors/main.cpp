#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void sortColors(vector<int>& nums) {
    //@ init
    int low = 0, mid = 0, high = (int)nums.size() - 1;
    //@ loop
    while (mid <= high) {
        //@ zero
        if (nums[mid] == 0) {
            swap(nums[low], nums[mid]);
            low++;
            mid++;
        //@ one
        } else if (nums[mid] == 1) {
            mid++;
        //@ two
        } else {
            swap(nums[mid], nums[high]);
            high--;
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
    sortColors(nums);
    //@ output
    for (int i = 0; i < n; i++) cout << (i ? " " : "") << nums[i];
    cout << "\n";
//@ -
}
