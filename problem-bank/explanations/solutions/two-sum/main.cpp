#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

pair<int, int> twoSum(const vector<int>& nums, int target) {
    //@ start
    unordered_map<int, int> place;
    for (int j = 0; j < (int)nums.size(); j++) {
        //@ check
        auto partner = place.find(target - nums[j]);
        if (partner != place.end()) return {partner->second, j};
        //@ add
        place[nums[j]] = j;
    //@ -
    }
    //@ never
    return {-1, -1};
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
    auto [i, j] = twoSum(nums, target);
    cout << i << " " << j << "\n";
//@ -
}
