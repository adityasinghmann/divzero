#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int largestXor(const vector<int>& nums) {
    //@ start
    int bits = 0;
    while (*max_element(nums.begin(), nums.end()) >> bits) bits++;
    // The children of a node are at 2 * node and 2 * node + 1.
    vector<int> next = {0, 0};
    for (int x : nums) {
        int node = 0;
        for (int k = bits - 1; k >= 0; k--) {
            //@ insert
            int bit = x >> k & 1;
            if (!next[2 * node + bit]) {
                next[2 * node + bit] = next.size() / 2;
                next.push_back(0);
                next.push_back(0);
            }
            node = next[2 * node + bit];
        //@ -
        }
    }
    int best = 0;
    for (int x : nums) {
        //@ begin
        int node = 0, result = 0;
        for (int k = bits - 1; k >= 0; k--) {
            //@ wish
            int bit = x >> k & 1;
            if (next[2 * node + 1 - bit]) {
                node = next[2 * node + 1 - bit];
                result += 1 << k;
            //@ settle
            } else {
                node = next[2 * node + bit];
            }
        //@ -
        }
        //@ record
        best = max(best, result);
    //@ -
    }
    //@ done
    return best;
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
    cout << largestXor(nums) << "\n";
//@ -
}
