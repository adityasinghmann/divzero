#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;

vector<array<int, 3>> threeSum(vector<int> nums) {
    //@ sort
    sort(nums.begin(), nums.end());
    vector<array<int, 3>> triples;
    int n = nums.size();
    //@ fix-first
    for (int i = 0; i < n - 2; i++) {
        //@ stop-early
        if (nums[i] > 0) break;
        //@ skip-first
        if (i > 0 && nums[i] == nums[i - 1]) continue;
        //@ init
        int left = i + 1, right = n - 1;
        //@ loop
        while (left < right) {
            //@ sum
            int sum = nums[i] + nums[left] + nums[right];
            //@ found
            if (sum == 0) {
                triples.push_back({nums[i], nums[left], nums[right]});
                left++;
                //@ skip-second
                while (left < right && nums[left] == nums[left - 1]) left++;
            //@ need-more
            } else if (sum < 0) {
                left++;
            //@ need-less
            } else {
                right--;
            }
        //@ -
        }
    }
    //@ done
    return triples;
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
    auto triples = threeSum(nums);
    for (auto& t : triples) cout << t[0] << " " << t[1] << " " << t[2] << "\n";
    if (triples.empty()) cout << "EMPTY\n";
//@ -
}
