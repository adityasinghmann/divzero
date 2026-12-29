#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

void extend(const vector<int>& nums, int start, vector<int>& chosen,
            vector<vector<int>>& out) {
    //@ loop
    for (int i = start; i < (int)nums.size(); i++) {
        //@ skip
        if (i > start && nums[i] == nums[i - 1]) continue;
        //@ choose
        chosen.push_back(nums[i]);
        out.push_back(chosen);
        //@ deeper
        extend(nums, i + 1, chosen, out);
        //@ undo
        chosen.pop_back();
    //@ -
    }
}

vector<vector<int>> subsets(vector<int>& nums) {
    //@ start
    sort(nums.begin(), nums.end());
    vector<vector<int>> out;
    vector<int> chosen;
    extend(nums, 0, chosen, out);
    return out;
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
    for (const auto& line : subsets(nums)) {
        for (size_t i = 0; i < line.size(); i++) cout << (i ? " " : "") << line[i];
        cout << "\n";
    }
//@ -
}
