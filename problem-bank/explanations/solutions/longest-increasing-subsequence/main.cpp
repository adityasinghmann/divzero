#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int longestIncreasing(const vector<int>& nums) {
    //@ start
    vector<int> tails;
    //@ loop
    for (int x : nums) {
        //@ find
        int spot = lower_bound(tails.begin(), tails.end(), x) - tails.begin();
        //@ extend
        if (spot == (int)tails.size()) {
            tails.push_back(x);
        //@ improve
        } else {
            tails[spot] = x;
        }
    //@ -
    }
    //@ done
    return tails.size();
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
    cout << longestIncreasing(nums) << "\n";
//@ -
}
