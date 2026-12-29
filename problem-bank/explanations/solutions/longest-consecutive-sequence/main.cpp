#include <algorithm>
#include <iostream>
#include <unordered_set>
#include <vector>
using namespace std;

int longestRun(const vector<int>& nums) {
    //@ start
    unordered_set<int> numbers(nums.begin(), nums.end());
    int best = 0;
    for (int x : numbers) {
        //@ skip
        if (numbers.count(x - 1)) continue;
        //@ count
        int end = x + 1;
        while (numbers.count(end)) end++;
        //@ best
        best = max(best, end - x);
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
    cout << longestRun(nums) << "\n";
//@ -
}
