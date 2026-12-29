#include <algorithm>
#include <array>
#include <climits>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> run(const vector<int>& nums, const vector<array<int, 3>>& ops) {
    //@ start
    int size = 1;
    while (size < (int)nums.size()) size *= 2;
    vector<int> tree(2 * size, INT_MAX), out;
    copy(nums.begin(), nums.end(), tree.begin() + size);
    //@ build
    for (int i = size - 1; i > 0; i--) tree[i] = min(tree[2 * i], tree[2 * i + 1]);
    for (auto [isSet, x, y] : ops) {
        if (isSet) {
            //@ set
            int i = x + size;
            tree[i] = y;
            while (i > 1) {
                //@ climb
                i /= 2;
                tree[i] = min(tree[2 * i], tree[2 * i + 1]);
            //@ -
            }
        } else {
            //@ query
            int best = INT_MAX;
            int left = x + size, right = y + size + 1;
            while (left < right) {
                //@ left
                if (left % 2 == 1) best = min(best, tree[left++]);
                //@ right
                if (right % 2 == 1) best = min(best, tree[--right]);
                //@ up
                left /= 2;
                right /= 2;
            //@ -
            }
            //@ answer
            out.push_back(best);
        //@ -
        }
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
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    cin >> count;
    vector<array<int, 3>> ops(count);
    for (auto& [isSet, x, y] : ops) {
        string op;
        cin >> op >> x >> y;
        isSet = op == "set";
    }
    for (int answer : run(nums, ops)) cout << answer << "\n";
//@ -
}
