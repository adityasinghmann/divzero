#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

void extend(const vector<int>& nums, vector<bool>& used, vector<int>& chosen,
            vector<vector<int>>& out) {
    //@ full
    if (chosen.size() == nums.size()) {
        out.push_back(chosen);
        return;
    }
    //@ loop
    for (size_t i = 0; i < nums.size(); i++) {
        if (used[i]) continue;
        //@ choose
        used[i] = true;
        chosen.push_back(nums[i]);
        //@ deeper
        extend(nums, used, chosen, out);
        //@ undo
        chosen.pop_back();
        used[i] = false;
    //@ -
    }
}

vector<vector<int>> permutations(vector<int>& nums) {
    //@ start
    sort(nums.begin(), nums.end());
    vector<vector<int>> out;
    vector<bool> used(nums.size());
    vector<int> chosen;
    extend(nums, used, chosen, out);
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
    for (const auto& line : permutations(nums)) {
        for (size_t i = 0; i < line.size(); i++) cout << (i ? " " : "") << line[i];
        cout << "\n";
    }
//@ -
}
