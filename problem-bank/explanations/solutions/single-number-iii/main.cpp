#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

pair<int, int> twoSingles(const vector<int>& nums) {
    //@ start
    int both = 0;
    //@ flip
    for (int x : nums) both ^= x;
    //@ split
    int bit = both & -both;
    int one = 0, other = 0;
    //@ groups
    for (int x : nums) {
        if (x & bit) one ^= x;
        else other ^= x;
    }
    //@ done
    return minmax({one, other});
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
    auto [small, large] = twoSingles(nums);
    cout << small << " " << large << "\n";
//@ -
}
