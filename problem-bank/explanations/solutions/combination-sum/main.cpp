#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

void extend(const vector<int>& nums, int start, int rest, vector<int>& chosen,
            vector<vector<int>>& out) {
    //@ found
    if (rest == 0) {
        out.push_back(chosen);
        return;
    }
    //@ loop
    for (int i = start; i < (int)nums.size(); i++) {
        if (nums[i] > rest) break;
        //@ choose
        chosen.push_back(nums[i]);
        //@ deeper
        extend(nums, i, rest - nums[i], chosen, out);
        //@ undo
        chosen.pop_back();
    //@ -
    }
}

vector<vector<int>> combinations(vector<int>& nums, int target) {
    //@ start
    sort(nums.begin(), nums.end());
    vector<vector<int>> out;
    vector<int> chosen;
    extend(nums, 0, target, chosen, out);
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
    int target;
    cin >> target;
    auto lines = combinations(nums, target);
    if (lines.empty()) cout << "EMPTY\n";
    for (const auto& line : lines) {
        for (size_t i = 0; i < line.size(); i++) cout << (i ? " " : "") << line[i];
        cout << "\n";
    }
//@ -
}
