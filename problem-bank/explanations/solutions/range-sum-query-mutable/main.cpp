#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<long long> run(vector<long long>& nums, const vector<array<int, 3>>& ops) {
    //@ start
    int n = nums.size();
    vector<long long> tree(n + 1);  // places are counted from 1
    vector<long long> out;
    auto add = [&](int i, long long change) {
        //@ add
        for (i++; i <= n; i += i & -i) tree[i] += change;
    //@ -
    };
    auto prefix = [&](int count) {
        //@ prefix
        long long total = 0;
        for (int i = count; i > 0; i -= i & -i) total += tree[i];
        return total;
    //@ -
    };
    //@ build
    for (int i = 0; i < n; i++) add(i, nums[i]);
    for (auto [isSet, x, y] : ops) {
        //@ set
        if (isSet) {
            add(x, y - nums[x]);
            nums[x] = y;
        //@ sum
        } else {
            out.push_back(prefix(y + 1) - prefix(x));
        }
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
    int n, count;
    cin >> n;
    vector<long long> nums(n);
    for (long long& x : nums) cin >> x;
    cin >> count;
    vector<array<int, 3>> ops(count);
    for (auto& [isSet, x, y] : ops) {
        string op;
        cin >> op >> x >> y;
        isSet = op == "set";
    }
    for (long long answer : run(nums, ops)) cout << answer << "\n";
//@ -
}
