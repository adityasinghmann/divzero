#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<int> smallest(const vector<int>& nums, const vector<pair<int, int>>& queries) {
    //@ start
    int n = nums.size();
    vector<vector<int>> table = {nums};
    vector<int> out;
    //@ double
    for (int half = 1; 2 * half <= n; half *= 2) {
        const vector<int>& row = table.back();
        vector<int> next(n - 2 * half + 1);
        for (int i = 0; i < (int)next.size(); i++) next[i] = min(row[i], row[i + half]);
        table.push_back(next);
    }
    for (auto [l, r] : queries) {
        //@ level
        int k = 31 - __builtin_clz(r - l + 1);
        //@ answer
        out.push_back(min(table[k][l], table[k][r - (1 << k) + 1]));
    //@ -
    }
    //@ done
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
    int count;
    cin >> count;
    vector<pair<int, int>> queries(count);
    for (auto& [l, r] : queries) cin >> l >> r;
    for (int answer : smallest(nums, queries)) cout << answer << "\n";
//@ -
}
